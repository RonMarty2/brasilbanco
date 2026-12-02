"""
Pruebas automáticas para el Tablero del Jefe (backend/tablero.py).

Usa los 3 archivos de ejemplo inventados en backend/tests/ejemplos_tablero/
(marcados explícitamente como ejemplo, sin datos reales).

Se puede ejecutar con:
    pytest backend/tests/test_tablero.py
o directamente con:
    python backend/tests/test_tablero.py
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Tuple
from urllib.parse import quote

from fastapi import FastAPI

TESTS_DIR = Path(__file__).resolve().parent
BACKEND_DIR = TESTS_DIR.parent
EJEMPLOS_DIR = TESTS_DIR / "ejemplos_tablero"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import tablero  # noqa: E402

FECHA_EJEMPLO = "2026-11-30"
FECHA_VACIA = "2026-12-25"


def _preparar_raiz_con_ejemplos(tmp_dir: str, fecha: str = FECHA_EJEMPLO) -> Path:
    raiz = Path(tmp_dir)
    carpeta_cierre = raiz / "SAAS" / "salidas" / fecha / "cierre"
    carpeta_cierre.mkdir(parents=True, exist_ok=True)
    for archivo in sorted(EJEMPLOS_DIR.glob("*.json")):
        shutil.copy2(archivo, carpeta_cierre / archivo.name)
    return raiz


async def _asgi_get(app: FastAPI, path: str, query_string: str = "") -> Tuple[int, Dict[str, Any]]:
    """Ejecuta una petición GET ASGI contra FastAPI sin requerir httpx."""
    status_code = 0
    body_chunks = []

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": quote(path).encode("ascii"),
        "root_path": "",
        "query_string": query_string.encode("utf-8"),
        "headers": [],
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
        "state": {},
    }

    async def receive() -> Dict[str, Any]:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: Dict[str, Any]) -> None:
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = int(message["status"])
        elif message["type"] == "http.response.body":
            body_chunks.append(message.get("body", b""))

    await app(scope, receive, send)
    raw = b"".join(body_chunks).decode("utf-8")
    return status_code, json.loads(raw)


def _get_sync(app: FastAPI, path: str, query_string: str = "") -> Tuple[int, Dict[str, Any]]:
    return asyncio.run(_asgi_get(app, path, query_string))


def test_ejemplos_marcados_como_ejemplo() -> None:
    """Verifica que existen los 3 JSON de ejemplo y están marcados como inventados."""
    archivos = sorted(EJEMPLOS_DIR.glob("*.json"))
    assert len(archivos) == 3, f"Se esperaban 3 JSON de ejemplo y hay {len(archivos)}"

    for archivo in archivos:
        data = json.loads(archivo.read_text(encoding="utf-8"))
        assert data.get("es_ejemplo") is True, f"{archivo.name} debe tener es_ejemplo=true"
        aviso = str(data.get("_aviso", "")).upper()
        assert "EJEMPLO" in aviso, f"{archivo.name} debe advertir que es un archivo de ejemplo"
        assert "Ejemplo" in str(data.get("grupo", "")), f"{archivo.name} debe usar nombre de grupo inventado"


def test_totales_y_semaforo_con_3_ejemplos() -> None:
    """Verifica totales de grupos, cierres, saldos, dudas, repetidos y orden del semáforo."""
    anterior = os.environ.get("BRASILBANCO_RAIZ")
    with tempfile.TemporaryDirectory() as tmp_dir:
        raiz = _preparar_raiz_con_ejemplos(tmp_dir)
        os.environ["BRASILBANCO_RAIZ"] = str(raiz)
        try:
            resumen = tablero.obtener_resumen_dia(FECHA_EJEMPLO)
        finally:
            if anterior is None:
                os.environ.pop("BRASILBANCO_RAIZ", None)
            else:
                os.environ["BRASILBANCO_RAIZ"] = anterior

    assert resumen["fecha"] == FECHA_EJEMPLO
    assert resumen["carpeta_existe"] is True
    assert resumen["vacio"] is False
    assert resumen["archivos_con_error"] == []

    tot = resumen["totales"]
    assert tot["total_grupos"] == 3
    assert tot["grupos_con_movimiento"] == 3
    assert tot["grupos_cerrados"] == 1
    assert tot["grupos_pendientes"] == 2
    assert tot["saldo_a_favor_total"] == 1660.5
    assert tot["saldo_en_contra_total"] == 840.25
    assert tot["saldo_neto_total"] == 820.25
    assert tot["total_reales"] == 10300.0
    assert tot["total_bolivianos"] == 22355.25
    assert tot["total_dudas"] == 3
    assert tot["total_comprobantes_repetidos"] == 1
    assert tot["semaforo"] == {"verde": 1, "amarillo": 1, "rojo": 1}

    # Orden esperado: rojo -> amarillo -> verde
    nombres = [g["grupo"] for g in resumen["grupos"]]
    semaforos = [g["semaforo"] for g in resumen["grupos"]]
    assert nombres == [
        "Ejemplo - Grupo Sur",
        "Ejemplo - Grupo Centro",
        "Ejemplo - Grupo Norte",
    ]
    assert semaforos == ["rojo", "amarillo", "verde"]

    # Avisos de comprobante repetido
    assert len(resumen["avisos_repetidos"]) == 1
    aviso = resumen["avisos_repetidos"][0]
    assert aviso["grupo"] == "Ejemplo - Grupo Sur"
    assert aviso["id_comprobante"] == "EJEMPLO-PIX-9001"
    assert aviso["monto"] == 500.0


def test_dia_vacio_sin_carpeta_sin_error() -> None:
    """Un día sin carpeta SAAS/salidas/<fecha>/cierre debe devolver vacío sin error."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        resumen = tablero.obtener_resumen_dia(FECHA_VACIA, raiz=Path(tmp_dir))

    assert resumen["fecha"] == FECHA_VACIA
    assert resumen["carpeta_existe"] is False
    assert resumen["vacio"] is True
    assert resumen["grupos"] == []
    assert resumen["avisos_repetidos"] == []
    assert resumen["archivos_con_error"] == []

    tot = resumen["totales"]
    assert tot["total_grupos"] == 0
    assert tot["grupos_con_movimiento"] == 0
    assert tot["grupos_cerrados"] == 0
    assert tot["grupos_pendientes"] == 0
    assert tot["saldo_a_favor_total"] == 0.0
    assert tot["saldo_en_contra_total"] == 0.0
    assert tot["saldo_neto_total"] == 0.0
    assert tot["total_dudas"] == 0
    assert tot["total_comprobantes_repetidos"] == 0
    assert tot["semaforo"] == {"verde": 0, "amarillo": 0, "rojo": 0}


def test_dia_con_carpeta_vacia_sin_archivos() -> None:
    """Una carpeta de cierre existente pero sin archivos JSON responde vacío sin error."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        raiz = Path(tmp_dir)
        (raiz / "SAAS" / "salidas" / "2026-12-26" / "cierre").mkdir(parents=True, exist_ok=True)
        resumen = tablero.obtener_resumen_dia("2026-12-26", raiz=raiz)

    assert resumen["carpeta_existe"] is True
    assert resumen["vacio"] is True
    assert resumen["totales"]["grupos_con_movimiento"] == 0


def test_json_danado_no_rompe_el_resumen() -> None:
    """Si un archivo JSON está dañado, se reporta aparte y los grupos válidos se suman igual."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        raiz = Path(tmp_dir)
        carpeta = raiz / "SAAS" / "salidas" / FECHA_EJEMPLO / "cierre"
        carpeta.mkdir(parents=True, exist_ok=True)
        shutil.copy2(
            EJEMPLOS_DIR / "ejemplo_01_grupo_norte.json",
            carpeta / "ejemplo_01_grupo_norte.json",
        )
        (carpeta / "archivo_roto.json").write_text("{no es json valido", encoding="utf-8")

        resumen = tablero.obtener_resumen_dia(FECHA_EJEMPLO, raiz=raiz)

    assert resumen["totales"]["grupos_con_movimiento"] == 1
    assert resumen["totales"]["saldo_a_favor_total"] == 1250.5
    assert len(resumen["archivos_con_error"]) == 1
    assert resumen["archivos_con_error"][0]["archivo"] == "archivo_roto.json"


def test_rutas_api_jefe() -> None:
    """Comprueba las rutas FastAPI /api/jefe/resumen, /api/jefe/dias y /api/jefe/grupos/{grupo}."""
    app = FastAPI()
    app.include_router(tablero.router)

    anterior = os.environ.get("BRASILBANCO_RAIZ")
    with tempfile.TemporaryDirectory() as tmp_dir:
        raiz = _preparar_raiz_con_ejemplos(tmp_dir)
        os.environ["BRASILBANCO_RAIZ"] = str(raiz)
        try:
            st_ok, data_ok = _get_sync(app, "/api/jefe/resumen", f"fecha={FECHA_EJEMPLO}")
            assert st_ok == 200
            assert data_ok["totales"]["grupos_con_movimiento"] == 3
            assert data_ok["totales"]["saldo_neto_total"] == 820.25

            st_vacio, data_vacio = _get_sync(app, "/api/jefe/resumen", f"fecha={FECHA_VACIA}")
            assert st_vacio == 200
            assert data_vacio["vacio"] is True
            assert data_vacio["totales"]["grupos_con_movimiento"] == 0

            st_bad, _ = _get_sync(app, "/api/jefe/resumen", "fecha=2026-99-99")
            assert st_bad == 400

            st_dias, data_dias = _get_sync(app, "/api/jefe/dias")
            assert st_dias == 200
            assert data_dias["dias"] == [{"fecha": FECHA_EJEMPLO, "grupos": 3}]

            st_grp, data_grp = _get_sync(
                app,
                "/api/jefe/grupos/Ejemplo - Grupo Norte",
                f"fecha={FECHA_EJEMPLO}",
            )
            assert st_grp == 200
            assert data_grp["semaforo"] == "verde"
            assert data_grp["saldo_a_favor"] == 1250.5

            st_404, _ = _get_sync(
                app,
                "/api/jefe/grupos/Grupo Inexistente",
                f"fecha={FECHA_EJEMPLO}",
            )
            assert st_404 == 404
        finally:
            if anterior is None:
                os.environ.pop("BRASILBANCO_RAIZ", None)
            else:
                os.environ["BRASILBANCO_RAIZ"] = anterior


def _ejecutar_todo() -> int:
    pruebas = [
        test_ejemplos_marcados_como_ejemplo,
        test_totales_y_semaforo_con_3_ejemplos,
        test_dia_vacio_sin_carpeta_sin_error,
        test_dia_con_carpeta_vacia_sin_archivos,
        test_json_danado_no_rompe_el_resumen,
        test_rutas_api_jefe,
    ]
    pasadas = 0
    lineas_detalle = []
    for fn in pruebas:
        try:
            fn()
            pasadas += 1
            lineas_detalle.append(f"  [OK] {fn.__name__}")
        except Exception as exc:
            lineas_detalle.append(f"  [FALLO] {fn.__name__}: {exc}")

    print(f"RESUMEN: {pasadas} de {len(pruebas)} pruebas pasadas (tablero del jefe)")
    for linea in lineas_detalle:
        print(linea)
    return 0 if pasadas == len(pruebas) else 1


if __name__ == "__main__":
    sys.exit(_ejecutar_todo())

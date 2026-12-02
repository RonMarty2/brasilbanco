"""
Pruebas reales del cierre de caja nocturno (backend/cierre.py y rutas /api/cierre/).

Usa BRASILBANCO_RAIZ si esta definida; si no, la carpeta padre de backend/.
Al ejecutarse como script o con pytest, produce un resumen compacto (<= 60 lineas)
y escribe el detalle completo en un archivo aparte.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

import openpyxl
import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import cierre  # noqa: E402


def _obtener_raiz_test() -> Path:
    env_raiz = os.environ.get("BRASILBANCO_RAIZ", "").strip()
    if env_raiz:
        return Path(env_raiz).resolve()
    return BACKEND_DIR.parent.resolve()


RAIZ = _obtener_raiz_test()
CHATS_DIR = RAIZ / "RONALD" / "_chats"
EXCEL_REAL_DIR = RAIZ / "RONALD" / "_whatsapp_excel"
HELIO_REAL = EXCEL_REAL_DIR / "HELIO 21.10.2026.xlsx"

_REGISTRO_DETALLE: List[Dict[str, Any]] = []


def _ruta_archivo_detalle() -> Path:
    base = BACKEND_DIR.parent / "storage" / "cierres"
    try:
        base.mkdir(parents=True, exist_ok=True)
        return base / "detalle_pruebas_cierre.txt"
    except OSError:
        return Path(tempfile.gettempdir()) / "detalle_pruebas_cierre.txt"


def _construir_resumen(registros: List[Dict[str, Any]], detalle_path: Path) -> str:
    grupos_eval = [r for r in registros if r.get("es_grupo")]
    cuadran = sum(1 for r in grupos_eval if r["estado"] == "OK")
    fallos = [r for r in registros if r["estado"] != "OK"]

    resumen = [
        "=== RESUMEN PRUEBAS CIERRE NOCTURNO ===",
        f"{cuadran} de {len(grupos_eval)} grupos cuadran | "
        f"Casos OK: {len(registros) - len(fallos)}/{len(registros)}",
    ]
    for r in registros:
        resumen.append(f"  - [{r['estado']}] {r['caso']}: {r['resumen']}")
    if fallos:
        resumen.append("Fallos:")
        for f in fallos:
            resumen.append(f"  * {f['caso']}: {f['resumen']}")
    resumen.append(f"Detalle completo: {detalle_path}")
    return "\n".join(resumen[:60])


def _escribir_resumen_y_detalle(
    registros: List[Dict[str, Any]],
    extra_log: str = "",
    imprimir: bool = True,
) -> Path:
    detalle_path = _ruta_archivo_detalle()
    lineas_detalle = ["=== DETALLE DE PRUEBAS CIERRE NOCTURNO ==="]
    for item in registros:
        lineas_detalle.append(f"\n--- {item['caso']} ({item['estado']}) ---")
        lineas_detalle.append(json.dumps(item["datos"], ensure_ascii=False, indent=2, default=str))
    if extra_log:
        lineas_detalle.append("\n--- SALIDA PYTEST ---")
        lineas_detalle.append(extra_log)
    detalle_path.write_text("\n".join(lineas_detalle) + "\n", encoding="utf-8")

    texto_resumen = _construir_resumen(registros, detalle_path)
    if imprimir:
        print(texto_resumen)
    return detalle_path


@pytest.fixture(scope="session", autouse=True)
def _reporte_sesion_cierre():
    _REGISTRO_DETALLE.clear()
    yield
    if _REGISTRO_DETALLE and os.environ.get("_CIERRE_TEST_MAIN") != "1":
        _escribir_resumen_y_detalle(_REGISTRO_DETALLE, imprimir=True)


def test_helio_21_10_cuadra_exacto(tmp_path: Path):
    """Caso real HELIO 21.10.2026: diferencia 0,00 contra su CAIXA real."""
    assert CHATS_DIR.is_dir(), f"Falta carpeta de chats: {CHATS_DIR}"
    assert HELIO_REAL.is_file(), f"Falta CAIXA real de HELIO 21.10: {HELIO_REAL}"

    grupos = cierre.listar_grupos_con_movimiento("21/10/2026", carpeta_chats=CHATS_DIR, raiz=RAIZ)
    assert any(g["cliente"].upper() == "HELIO" for g in grupos)

    res = cierre.armar_caixa_grupo(
        dia="21/10/2026",
        cliente_o_archivo="HELIO",
        carpeta_chats=CHATS_DIR,
        ruta_real=HELIO_REAL,
        salida_dir=tmp_path,
        raiz=RAIZ,
    )

    _REGISTRO_DETALLE.append(
        {
            "caso": "HELIO 21/10/2026",
            "es_grupo": True,
            "estado": "OK" if (res["comparacion"] and res["comparacion"]["cuadra"]) else "FALLO",
            "resumen": (
                f"saldo={res['saldo_final']:.2f}, real={res['comparacion']['saldo_final_real']:.2f}, "
                f"dif={res['comparacion']['diferencia_total']:.2f}, dudas={res['cantidad_dudas']}"
            ),
            "datos": res,
        }
    )

    excel_generado = Path(res["excel_path"])
    assert excel_generado.is_file()
    wb = openpyxl.load_workbook(str(excel_generado), data_only=False)
    try:
        assert wb.active["A1"].value == pytest.approx(2.34, abs=1e-4)
        assert wb.active["F62"].value == pytest.approx(155.29, abs=0.01)
    finally:
        wb.close()

    assert res["con_multimedia"] is True
    assert res["saldo_ayer"] == pytest.approx(155.29, abs=0.01)
    assert res["saldo_final"] == pytest.approx(662.56, abs=0.01)
    assert res["cantidad_dudas"] == 0
    assert res["semaforo"] == "verde"

    comp = res["comparacion"]
    assert comp is not None
    assert comp["diferencia_total"] == pytest.approx(0.0, abs=0.01)
    assert comp["cuadra"] is True
    assert len(comp["por_bloque"]) >= 3
    assert all(abs(b["diferencia_saldo"]) < 0.011 for b in comp["por_bloque"])


def test_karina_30_11(tmp_path: Path):
    """Caso real KARINA 30.11.2026: detecta movimiento, arrastra saldo de 28/11 y arma bloques."""
    assert CHATS_DIR.is_dir(), f"Falta carpeta de chats: {CHATS_DIR}"

    grupos = cierre.listar_grupos_con_movimiento("30/11/2026", carpeta_chats=CHATS_DIR, raiz=RAIZ)
    nombres = {g["cliente"].upper() for g in grupos}
    assert "KARINA" in nombres
    assert "LIDIANE" in nombres
    # JOSE ALBERTO solo tuvo saludos y tasas el 30/11: no debe aparecer con movimiento
    assert not any("JOSE" in cierre._norm_ascii(n) for n in nombres)

    res = cierre.armar_caixa_grupo(
        dia="30/11/2026",
        cliente_o_archivo="KARINA",
        carpeta_chats=CHATS_DIR,
        salida_dir=tmp_path,
        raiz=RAIZ,
    )

    ok_karina = (
        Path(res["excel_path"]).is_file()
        and abs((res["saldo_ayer"] or 0.0) - 1486.92) < 0.011
        and len(res["bloques"]) >= 3
        and res["total_enviamos_bs"] > 50000
    )
    _REGISTRO_DETALLE.append(
        {
            "caso": "KARINA 30/11/2026",
            "es_grupo": True,
            "estado": "OK" if ok_karina else "FALLO",
            "resumen": (
                f"total={res['total_enviamos_bs']:.2f} Bs, saldo_ayer={res['saldo_ayer']}, "
                f"bloques={len(res['bloques'])}, dudas={res['cantidad_dudas']}"
            ),
            "datos": res,
        }
    )

    assert Path(res["excel_path"]).is_file()
    assert res["saldo_ayer"] == pytest.approx(1486.92, abs=0.01)
    assert len(res["bloques"]) >= 3
    assert res["total_enviamos_bs"] > 50000
    assert res["cantidad_dudas"] >= 1
    assert res["semaforo"] == "amarillo"
    for duda in res["por_confirmar"]:
        assert set(duda.keys()) == {"monto", "hora", "motivo", "archivo_foto"}


def test_lidiane_30_11(tmp_path: Path):
    """Caso real LIDIANE 30.11.2026: arrastra saldo 72.850,01 y registra dudas del chat."""
    assert CHATS_DIR.is_dir(), f"Falta carpeta de chats: {CHATS_DIR}"

    res = cierre.armar_caixa_grupo(
        dia="30/11/2026",
        cliente_o_archivo="LIDIANE",
        carpeta_chats=CHATS_DIR,
        salida_dir=tmp_path,
        raiz=RAIZ,
    )

    ok_lidiane = (
        Path(res["excel_path"]).is_file()
        and abs((res["saldo_ayer"] or 0.0) - 72850.01) < 0.011
        and res["total_enviamos_bs"] >= 100000
        and res["cantidad_dudas"] >= 1
    )
    _REGISTRO_DETALLE.append(
        {
            "caso": "LIDIANE 30/11/2026",
            "es_grupo": True,
            "estado": "OK" if ok_lidiane else "FALLO",
            "resumen": (
                f"total={res['total_enviamos_bs']:.2f} Bs, saldo_ayer={res['saldo_ayer']}, "
                f"dudas={res['cantidad_dudas']}"
            ),
            "datos": res,
        }
    )

    assert Path(res["excel_path"]).is_file()
    assert res["saldo_ayer"] == pytest.approx(72850.01, abs=0.01)
    assert res["total_enviamos_bs"] >= 100000
    assert res["cantidad_dudas"] >= 1
    assert res["semaforo"] == "amarillo"


def test_dia_sin_movimiento_cero_grupos(tmp_path: Path):
    """Un dia sin movimiento (domingo 29/11 real + chat sintetico de solo saludos) devuelve 0 grupos."""
    grupos_domingo = cierre.listar_grupos_con_movimiento(
        "29/11/2026", carpeta_chats=CHATS_DIR, raiz=RAIZ
    )
    res_domingo = cierre.armar_cierre_dia(
        "29/11/2026", carpeta_chats=CHATS_DIR, salida_dir=tmp_path, raiz=RAIZ
    )

    # Chat sintetico donde solo hay saludos y tasas (sin pedidos, Pix ni pagos QR)
    carpeta_sint = tmp_path / "chats_saludos"
    carpeta_sint.mkdir(parents=True, exist_ok=True)
    (carpeta_sint / "CLIENTE PRUEBA - NC VARGAS.txt").write_text(
        "\n".join(
            [
                "01/12/2026, 09:05 - PAGAMENTOS 🚀: Bom dia amigos e clientes!",
                "❌2,14❌",
                "01/12/2026, 09:10 - Cliente: Bom dia",
                "01/12/2026, 12:15 - PAGAMENTOS 🚀: ❌2,135❌",
                "01/12/2026, 20:30 - PAGAMENTOS 🚀: ⚠️estamos encerrando nossas operações por hoje⚠️",
                "01/12/2026, 21:00 - Cliente: ✅",
            ]
        ),
        encoding="utf-8",
    )
    grupos_saludos = cierre.listar_grupos_con_movimiento(
        "01/12/2026", carpeta_chats=carpeta_sint, raiz=RAIZ
    )

    ok_cero = (
        len(grupos_domingo) == 0
        and res_domingo["total_grupos"] == 0
        and len(grupos_saludos) == 0
    )
    _REGISTRO_DETALLE.append(
        {
            "caso": "Dia sin movimiento (29/11 real + saludos)",
            "es_grupo": False,
            "estado": "OK" if ok_cero else "FALLO",
            "resumen": f"domingo={len(grupos_domingo)} grupos, saludos={len(grupos_saludos)} grupos",
            "datos": {"domingo": res_domingo, "saludos": grupos_saludos},
        }
    )

    assert grupos_domingo == []
    assert res_domingo["total_grupos"] == 0
    assert res_domingo["grupos"] == []
    assert grupos_saludos == []


def test_api_cierre_endpoints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Prueba las rutas nuevas /api/cierre/* sin alterar rutas existentes."""
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "remesas_test.db"))
    salidas_tmp = tmp_path / "cierres"
    salidas_tmp.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(cierre, "carpeta_salidas_base", lambda: salidas_tmp)

    import main  # noqa: E402

    monkeypatch.setattr(main.backup, "respaldar", lambda: tmp_path / "noop.db")
    client = TestClient(main.app)

    # 1. Dia sin movimiento
    r_vacio = client.get("/api/cierre/grupos", params={"dia": "29/11/2026"})
    assert r_vacio.status_code == 200
    assert r_vacio.json()["total_grupos"] == 0

    # 2. Listar grupos con movimiento del 30/11
    r_grupos = client.get("/api/cierre/grupos", params={"dia": "30/11/2026"})
    assert r_grupos.status_code == 200
    clientes_30 = {g["cliente"].upper() for g in r_grupos.json()["grupos"]}
    assert "KARINA" in clientes_30

    # 3. Armar un grupo (HELIO 21/10) y descargar Excel
    r_armar = client.post(
        "/api/cierre/armar-grupo",
        json={"dia": "21/10/2026", "cliente": "HELIO"},
    )
    assert r_armar.status_code == 200
    datos_helio = r_armar.json()
    assert datos_helio["saldo_final"] == pytest.approx(662.56, abs=0.01)
    assert datos_helio["semaforo"] == "verde"

    r_excel = client.get(
        "/api/cierre/excel",
        params={"dia": "21/10/2026", "archivo": datos_helio["excel_nombre"]},
    )
    assert r_excel.status_code == 200
    assert r_excel.content[:2] == b"PK"

    # 4. Bloquear path traversal en descarga de Excel
    r_mal = client.get(
        "/api/cierre/excel",
        params={"dia": "21/10/2026", "archivo": "../../main.py"},
    )
    assert r_mal.status_code in (400, 403, 404)

    # 5. Comparar subiendo el Excel real de HELIO 21.10
    with open(HELIO_REAL, "rb") as f_real:
        r_comp = client.post(
            "/api/cierre/comparar",
            data={"dia": "21/10/2026", "cliente": "HELIO"},
            files={
                "archivo_real": (
                    HELIO_REAL.name,
                    f_real,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert r_comp.status_code == 200
    comp = r_comp.json()["comparacion"]
    assert comp["diferencia_total"] == pytest.approx(0.0, abs=0.01)
    assert comp["cuadra"] is True

    # 6. Verificar que no quedaron archivos temporales en RONALD/_analisis
    analisis_dir = RAIZ / "RONALD" / "_analisis"
    restos = list(analisis_dir.glob("CAIXA__cierre_*.xlsx"))
    assert restos == []

    _REGISTRO_DETALLE.append(
        {
            "caso": "Endpoints /api/cierre/* + limpieza",
            "es_grupo": False,
            "estado": "OK",
            "resumen": "grupos, armar-grupo, excel, path-traversal y comparar OK; 0 temporales en _analisis",
            "datos": {"helio_api": datos_helio, "comparacion_api": comp},
        }
    )


if __name__ == "__main__":
    import contextlib
    import io

    os.environ["_CIERRE_TEST_MAIN"] = "1"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        codigo = pytest.main([__file__, "-q"])
    detalle = _escribir_resumen_y_detalle(_REGISTRO_DETALLE, extra_log=buf.getvalue(), imprimir=True)
    if codigo != 0:
        print(f"Hubo fallos en pytest (codigo {codigo}). Revisa: {detalle}")
    sys.exit(codigo)

"""Pruebas de App 2 — Hoja por cliente (`backend/hoja_cliente.py`).

Cubre:
1. YANAILDE 28.11.2026 (día completo exacto, con subida de hoja real y descarga Excel).
2. STALIN 26.11.2026 (noviembre, de las 18 hojas de `probar_18_hojas.py`).
3. FABRICIO 17.08.2026 (agosto-octubre histórico, sin parchear `glob.glob`, con precios exactos).
4. MARCOS MEZA 08.09.2026 (detección de pagos QR sin texto en POR CONFIRMAR).
5. EJEMPLO INVENTADO: ráfaga mixta (monto con texto + QR sobrante sin texto) y saldo anterior con signo sin mensajes hoy.
6. Rutas `/api/hoja/`, rechazo de parámetros extra, `chat` restringido a nombre en `_chats/` y validaciones.
7. Regresión (EJEMPLO INVENTADO): saldo anterior con fecha al final, guion separador y cero inicial en fecha.
8. Regresión (EJEMPLO INVENTADO): Pix sin tasa separado del bloque con tasa y >8 tasas valorizadas a su tasa real.
9. Regresión (EJEMPLO INVENTADO): exceso >83 filas en plantilla Excel y estado «Pendiente de confirmar» con dudas.
10. Regresión: archivo `.xlsx` corrupto en `hoja_real` devuelve 400 amigable (no 500).

Se puede ejecutar con `pytest backend/tests/test_hoja.py` o directamente con `python backend/tests/test_hoja.py`.
"""
import io
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import openpyxl
from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import hoja_cliente  # noqa: E402


class _RespuestaSimple:
    def __init__(self, status_code: int, body: Any = None, raw_bytes: bytes = b""):
        self.status_code = status_code
        self._body = body
        self.content = raw_bytes

    def json(self) -> Any:
        return self._body


class _ClienteDirectoFallback:
    """Fallback sin `httpx`: solo convierte errores esperados (400/HTTPException), nunca oculta 500."""

    def get(self, url: str) -> _RespuestaSimple:
        if url == "/api/hoja/clientes":
            try:
                return _RespuestaSimple(200, hoja_cliente.api_listar_clientes())
            except HTTPException as exc:
                return _RespuestaSimple(exc.status_code, {"detail": exc.detail})
        if url.startswith("/api/hoja/descargar?archivo="):
            from urllib.parse import unquote
            archivo = unquote(url.split("archivo=", 1)[1])
            try:
                resp = hoja_cliente.api_descargar_excel(archivo=archivo)
                return _RespuestaSimple(200, None, Path(resp.path).read_bytes())
            except HTTPException as exc:
                return _RespuestaSimple(exc.status_code, {"detail": exc.detail})
        return _RespuestaSimple(404, {"detail": "No encontrado"})

    def post(
        self,
        url: str,
        json: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
    ) -> _RespuestaSimple:
        if url != "/api/hoja/armar":
            return _RespuestaSimple(404, {"detail": "No encontrado"})
        ruta_tmp: Optional[Path] = None
        try:
            campos = json if json is not None else (data or {})
            payload = hoja_cliente.ArmarHojaRequest(**campos)
            if files and "hoja_real" in files:
                nom, fh, _ct = files["hoja_real"]
                if not str(nom).lower().endswith(".xlsx"):
                    return _RespuestaSimple(400, {"detail": "La hoja real debe ser un archivo Excel (.xlsx)."})
                fd, tmp_name = tempfile.mkstemp(prefix="test_real_", suffix=".xlsx")
                os.close(fd)
                ruta_tmp = Path(tmp_name)
                ruta_tmp.write_bytes(fh.read())
            res = hoja_cliente.armar_hoja_cliente(
                cliente=payload.cliente,
                fecha=payload.dia,
                chat=payload.chat,
                ruta_real=ruta_tmp,
            )
            return _RespuestaSimple(200, res)
        except HTTPException as exc:
            return _RespuestaSimple(exc.status_code, {"detail": exc.detail})
        except (ValidationError, ValueError) as exc:
            return _RespuestaSimple(400, {"detail": str(exc)})
        finally:
            if ruta_tmp is not None:
                ruta_tmp.unlink(missing_ok=True)


def _crear_cliente() -> Any:
    app = FastAPI()
    app.include_router(hoja_cliente.router)
    try:
        from fastapi.testclient import TestClient
        return TestClient(app)
    except (ImportError, RuntimeError):
        return _ClienteDirectoFallback()


CLIENT = _crear_cliente()


def test_yanailde_28_11_dia_completo_exacto():
    """Yanailde 28.11.2026: día completo exacto frente a la hoja real subida."""
    ruta_real = hoja_cliente.obtener_dir_ronald() / "YANAILDE 28.11.2026.xlsx"
    assert ruta_real.is_file(), f"Falta la hoja real: {ruta_real}"

    with open(ruta_real, "rb") as fh:
        resp = CLIENT.post(
            "/api/hoja/armar",
            data={"cliente": "YANAILDE", "dia": "28.11.2026"},
            files={
                "hoja_real": (
                    ruta_real.name,
                    fh,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert resp.status_code == 200, resp.json()
    data = resp.json()

    assert data["totales"]["cantidad_pix"] == 7, data["totales"]
    assert data["totales"]["total_reales"] == 42805.0, data["totales"]
    assert len(data["bloques_precio"]) == 1, data["bloques_precio"]
    assert data["bloques_precio"][0]["precio"] == 2.125
    assert data["bloques_precio"][0]["columna"] == "C"

    pagos = data["pagos_bs"]
    assert pagos["saldo_ayer"] == -222555.5, pagos
    assert pagos["arrastre_incluido"] is True
    assert pagos["pagos_dia"] == [18580.0], pagos
    assert pagos["valores_columna_p"] == [-222555.5, 18580.0], pagos
    assert data["por_confirmar"] == [], f"No se esperaban dudas en Yanailde 28.11: {data['por_confirmar']}"

    comp = data["comparacion_real"]
    assert comp is not None, "Faltó la comparación con la hoja real subida"
    assert comp["resultado"] == "IGUAL", comp
    assert comp["falta_en_armada"] == []
    assert comp["sobra_en_armada"] == []
    assert comp["taxas_aciertos"] == 7 and comp["taxas_comparados"] == 7, comp
    assert abs(comp["a30_diferencia"]) <= 0.01, comp
    assert comp["pagos_p_hallados"] == comp["pagos_p_real_total"] and comp["pagos_p_real_total"] >= 2, comp
    assert abs(comp["n11_armada"] - comp["n11_real"]) <= 0.01, comp

    ruta_xlsx = Path(data["excel"]["ruta_absoluta"])
    assert ruta_xlsx.is_file(), f"No se creó el Excel en {ruta_xlsx}"
    wb = openpyxl.load_workbook(str(ruta_xlsx), data_only=False)
    try:
        ws = wb.active
        assert ws["B4"].value == 2.125
        assert ws["P4"].value == -222555.5
        assert ws["P5"].value == 18580.0
        suma_c = round(
            sum(float(ws[f"C{r}"].value) for r in range(4, 87) if isinstance(ws[f"C{r}"].value, (int, float))),
            2,
        )
        assert suma_c == 42805.0, suma_c
    finally:
        wb.close()

    desc = CLIENT.get(data["excel"]["url_descarga"])
    assert desc.status_code == 200
    assert desc.content[:2] == b"PK" and len(desc.content) > 1000


def test_stalin_26_11_noviembre_de_18_hojas():
    """Hoja 1 adicional de probar_18_hojas.py (noviembre): STALIN 26.11.2026."""
    resp = CLIENT.post(
        "/api/hoja/armar",
        json={"cliente": "STALIN", "dia": "26.11.2026"},
    )
    assert resp.status_code == 200, resp.json()
    data = resp.json()

    assert data["fuente_bass"] == "noviembre"
    ruta_real = hoja_cliente.obtener_dir_ronald() / "_whatsapp_excel" / "nov" / "STALIN 26.11.2026.xlsx"
    comp = hoja_cliente.comparar_con_hoja_real(data, ruta_real)
    assert comp["resultado"] == "IGUAL", comp
    assert comp["falta_en_armada"] == []
    assert comp["sobra_en_armada"] == []
    assert data["totales"]["cantidad_pix"] == comp["reales_real_cantidad"] > 0
    assert any(item["tipo"] == "sin_chat" for item in data["por_confirmar"])
    assert Path(data["excel"]["ruta_absoluta"]).is_file()


def test_fabricio_17_08_historico_de_18_hojas():
    """Hoja 2 adicional de probar_18_hojas.py (ago-oct histórico): FABRICIO 17.08.2026."""
    resp = CLIENT.post(
        "/api/hoja/armar",
        json={"cliente": "FABRICIO", "dia": "2026-08-17"},
    )
    assert resp.status_code == 200, resp.json()
    data = resp.json()

    assert data["fecha"] == "17.08.2026"
    assert data["fuente_bass"] == "historico"
    ruta_real = hoja_cliente.obtener_dir_ronald() / "_whatsapp_excel" / "FABRICIO 17.08.2026.xlsx"
    comp = hoja_cliente.comparar_con_hoja_real(data, ruta_real)
    assert comp["resultado"] == "IGUAL", comp
    assert comp["falta_en_armada"] == []
    assert comp["sobra_en_armada"] == []
    assert comp["taxas_comparados"] > 0 and comp["taxas_aciertos"] == comp["taxas_comparados"], comp
    assert abs(comp["a30_diferencia"]) <= 0.02, comp
    assert Path(data["excel"]["ruta_absoluta"]).is_file()


def test_por_confirmar_pagos_qr_sin_texto_marcos_meza_08_09():
    """Detecta pagos QR sin monto escrito en el chat (MARCOS MEZA 08.09.2026)."""
    resp = CLIENT.post(
        "/api/hoja/armar",
        json={"cliente": "MARCOS MEZA", "dia": "08.09.2026"},
    )
    assert resp.status_code == 200, resp.json()
    data = resp.json()

    assert data["chat_usado"] == "MARCOS MEZA - NC VARGAS.txt"
    assert len(data["pagos_bs"]["pagos_dia"]) == 7, data["pagos_bs"]
    qr_dudas = [item for item in data["por_confirmar"] if item["tipo"] == "pago_qr_sin_texto"]
    assert len(qr_dudas) >= 3, f"Se esperaban al menos 3 pagos QR sin texto, hallados: {qr_dudas}"


def test_ejemplo_inventado_rafaga_mixta_y_saldo_anterior():
    """EJEMPLO INVENTADO (solo prueba unitaria): ráfaga mixta QR y saldo de ayer sin mensajes hoy."""
    lc = hoja_cliente.cargar_llenar_cliente()

    msgs_ejemplo = [
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 685, "hora_str": "11:25", "autor": "+591 70000001", "texto": "<Multimedia omitido>"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 685, "hora_str": "11:25", "autor": "+591 70000001", "texto": "1.500"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 686, "hora_str": "11:26", "autor": "+591 70000001", "texto": "<Multimedia omitido>"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 690, "hora_str": "11:30", "autor": "PAGAMENTOS 🚀", "texto": "<Multimedia omitido>"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 690, "hora_str": "11:30", "autor": "PAGAMENTOS 🚀", "texto": "<Multimedia omitido>"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 691, "hora_str": "11:31", "autor": "PAGAMENTOS 🚀", "texto": "<Multimedia omitido>"},
        {"fecha": "1/12/2026", "dmy": (1, 12, 2026), "hora_min": 691, "hora_str": "11:31", "autor": "PAGAMENTOS 🚀", "texto": "<Multimedia omitido>"},
    ]
    dudas, _elim = hoja_cliente._detectar_pagos_qr_sin_texto(lc, msgs_ejemplo)
    assert len(dudas) == 1, dudas
    assert dudas[0]["tipo"] == "pago_qr_sin_texto"
    assert dudas[0]["pagos_estimados"] == 1
    assert dudas[0]["hora"] == "11:30"

    chat_ejemplo = "30/11/2026, 21:50 - Carlos Vargas: Cliente debe 1.250,50\n"
    fd, tmp_path = tempfile.mkstemp(prefix="ejemplo_chat_", suffix=".txt")
    os.close(fd)
    ruta_tmp = Path(tmp_path)
    try:
        ruta_tmp.write_text(chat_ejemplo, encoding="utf-8")
        saldo, fecha_ant, dias_dif = hoja_cliente._extraer_saldo_anterior_con_signo(lc, ruta_tmp, "01.12.2026")
        assert saldo == 1250.5, (saldo, fecha_ant, dias_dif)
        assert fecha_ant == "30.11.2026"
        assert dias_dif == 1
    finally:
        ruta_tmp.unlink(missing_ok=True)


def test_regresion_saldo_anterior_fecha_y_guion():
    """EJEMPLO INVENTADO: fecha al final («Devemos 500 del 05/09»), guion separador («Saldo - 500») y 0,00."""
    lc = hoja_cliente.cargar_llenar_cliente()

    def _leer_saldo(linea_chat: str, fecha_consulta: str) -> Optional[float]:
        fd, tmp_path = tempfile.mkstemp(prefix="reg_saldo_", suffix=".txt")
        os.close(fd)
        ruta_tmp = Path(tmp_path)
        try:
            ruta_tmp.write_text(linea_chat + "\n", encoding="utf-8")
            saldo, _f, _d = hoja_cliente._extraer_saldo_anterior_con_signo(lc, ruta_tmp, fecha_consulta)
            return saldo
        finally:
            ruta_tmp.unlink(missing_ok=True)

    # Con el error viejo tomaba "09" de la fecha -> -9.0; con el arreglo devuelve -500.0
    assert _leer_saldo("05/09/2026, 22:10 - Helio: Devemos 500 del 05/09", "06.09.2026") == -500.0
    # Con el error viejo tomaba "- 500" como negativo -> -500.0; con el arreglo devuelve +500.0
    assert _leer_saldo("05/09/2026, 22:15 - Helio: Saldo - 500", "06.09.2026") == 500.0
    # Signo negativo pegado al número sí se respeta
    assert _leer_saldo("05/09/2026, 22:20 - Helio: Saldo -500,25", "06.09.2026") == -500.25
    # Saldo cero devuelve 0.0 (no -0.0 ni valor fantasma)
    assert _leer_saldo("05/09/2026, 22:25 - Helio: Devemos 0,00", "06.09.2026") == 0.0


def test_regresion_bloques_sin_tasa_y_mas_de_8_tasas():
    """EJEMPLO INVENTADO: Pix sin tasa no se suma a B4 y >8 tasas se valorizan con su tasa real."""
    # Caso A: 1 Pix con tasa 2.10 + 1 Pix con tasa None -> no debe descuadrar bloques vs debe_bs
    asig_mixto = [
        ((100.0, "Bass 01-12.xlsx", "nexus", 4, "cli", 600, "10:00", (1, 12)), 2.10, "OK_HORA_BASS"),
        ((100.0, "Bass 01-12.xlsx", "nexus", 5, "cli", None, None, None), None, "SIN_EVENTOS"),
    ]
    bloques, debe_bs, dudas, _avisos = hoja_cliente._construir_bloques_y_totales(asig_mixto, [2.10])
    assert debe_bs == 210.0, debe_bs
    assert round(sum(b["total_bs"] for b in bloques), 2) == debe_bs, bloques
    assert any(b["precio"] is None and b["total_bs"] == 0.0 for b in bloques), bloques
    assert any(d["tipo"] == "pix_sin_precio" for d in dudas), dudas

    # Caso B: 9 tasas distintas -> la 9.ª (2.90) debe valorizarse a 2.90, no a la 1.ª (2.10)
    tasas_9 = [2.10, 2.20, 2.30, 2.40, 2.50, 2.60, 2.70, 2.80, 2.90]
    asig_9 = [
        ((100.0, "Bass 01-12.xlsx", "nexus", 4 + i, "cli", 600 + i, "10:00", (1, 12)), t, "OK_HORA_BASS")
        for i, t in enumerate(tasas_9)
    ]
    bloques9, debe9, dudas9, _avisos9 = hoja_cliente._construir_bloques_y_totales(asig_9, tasas_9)
    esperado_9 = round(sum(100.0 * t for t in tasas_9), 2)
    assert debe9 == esperado_9, (debe9, esperado_9)
    assert round(sum(b["total_bs"] for b in bloques9), 2) == esperado_9
    assert any(d["tipo"] == "mas_de_8_precios" for d in dudas9)
    assert bloques9[8]["en_excel"] is False and bloques9[8]["precio"] == 2.90


def test_regresion_limite_83_filas_y_estado_pendiente():
    """EJEMPLO INVENTADO: >83 filas avisan exceso y 0==0 con dudas no se marca Cuadrada."""
    dif, estado = hoja_cliente._evaluar_estado_saldo(
        debe_bs=0.0,
        enviado_bs=0.0,
        por_confirmar=[{"tipo": "sin_precio"}, {"tipo": "sin_chat"}],
    )
    assert dif == 0.0 and estado == "Pendiente de confirmar", estado

    dif_ok, estado_ok = hoja_cliente._evaluar_estado_saldo(
        debe_bs=1000.0,
        enviado_bs=1000.0,
        por_confirmar=[],
    )
    assert dif_ok == 0.0 and estado_ok == "Cuadrada (cerrada)", estado_ok

    lc = hoja_cliente.cargar_llenar_cliente()
    plantilla = Path(lc.PLANTILLA)
    bloques_85 = [
        {
            "columna": "C",
            "celda_precio": "B4",
            "precio": 2.10,
            "en_excel": True,
            "pix": [{"monto": 10.0} for _ in range(85)],
        }
    ]
    pagos_84 = [5.0 for _ in range(84)]
    fd, tmp_xlsx = tempfile.mkstemp(prefix="reg_83_", suffix=".xlsx")
    os.close(fd)
    ruta_tmp = Path(tmp_xlsx)
    try:
        pix_fuera, pagos_fuera = hoja_cliente._escribir_excel_hoja(plantilla, ruta_tmp, bloques_85, pagos_84)
        assert pix_fuera == 2, pix_fuera
        assert pagos_fuera == 1, pagos_fuera
    finally:
        ruta_tmp.unlink(missing_ok=True)


def test_regresion_hoja_real_corrupta_devuelve_400():
    """Subir un archivo `.xlsx` dañado en `hoja_real` debe devolver 400 amigable, no 500."""
    fake_xlsx = io.BytesIO(b"esto no es un archivo excel valido")
    resp = CLIENT.post(
        "/api/hoja/armar",
        data={"cliente": "YANAILDE", "dia": "28.11.2026"},
        files={
            "hoja_real": (
                "corrupto.xlsx",
                fake_xlsx,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert resp.status_code == 400, (resp.status_code, resp.json())
    assert ".py" not in resp.json().get("detail", "")


def test_rutas_clientes_y_validaciones():
    """Valida GET /api/hoja/clientes, parámetros extra rechazados, `chat` seguro y descargas."""
    r_cli = CLIENT.get("/api/hoja/clientes")
    assert r_cli.status_code == 200
    cuerpo = r_cli.json()
    nombres = {c["nombre"] for c in cuerpo["clientes"]}
    assert {"YANAILDE", "STALIN", "FABRICIO"}.issubset(nombres)
    assert len(cuerpo["dias_disponibles"]) > 0

    r_fecha = CLIENT.post("/api/hoja/armar", json={"cliente": "YANAILDE", "dia": "99.99.2026"})
    assert r_fecha.status_code == 400

    r_extra = CLIENT.post("/api/hoja/armar", json={"cliente": "YANAILDE", "dia": "28.11.2026", "regex": ".*"})
    assert r_extra.status_code == 400

    r_chat_ruta = CLIENT.post(
        "/api/hoja/armar",
        json={"cliente": "YANAILDE", "dia": "28.11.2026", "chat": "../COMO_SE_LLENA.md"},
    )
    assert r_chat_ruta.status_code == 400
    assert ".py" not in r_chat_ruta.json().get("detail", "")

    r_chat_404 = CLIENT.post(
        "/api/hoja/armar",
        json={"cliente": "YANAILDE", "dia": "28.11.2026", "chat": "NO_EXISTE.txt"},
    )
    assert r_chat_404.status_code == 400
    assert "No encontré el chat" in r_chat_404.json().get("detail", "")

    r_trav = CLIENT.get("/api/hoja/descargar?archivo=../COMO_SE_LLENA.md")
    assert r_trav.status_code in (400, 403)

    r_404 = CLIENT.get("/api/hoja/descargar?archivo=NO_EXISTE_999.xlsx")
    assert r_404.status_code == 404


def _correr_resumen() -> int:
    pruebas: Tuple[Tuple[str, Any], ...] = (
        ("YANAILDE 28.11 (día completo exacto + hoja real)", test_yanailde_28_11_dia_completo_exacto),
        ("STALIN 26.11 (noviembre, 18 hojas)", test_stalin_26_11_noviembre_de_18_hojas),
        ("FABRICIO 17.08 (histórico, 18 hojas)", test_fabricio_17_08_historico_de_18_hojas),
        ("MARCOS MEZA 08.09 (POR CONFIRMAR QR sin texto)", test_por_confirmar_pagos_qr_sin_texto_marcos_meza_08_09),
        ("EJEMPLO INVENTADO (ráfaga mixta + saldo con signo)", test_ejemplo_inventado_rafaga_mixta_y_saldo_anterior),
        ("Regresión saldo anterior (fecha al final / guion)", test_regresion_saldo_anterior_fecha_y_guion),
        ("Regresión bloques sin tasa y >8 tasas", test_regresion_bloques_sin_tasa_y_mas_de_8_tasas),
        ("Regresión límite 83 filas y estado pendiente", test_regresion_limite_83_filas_y_estado_pendiente),
        ("Regresión hoja real corrupta -> 400", test_regresion_hoja_real_corrupta_devuelve_400),
        ("Rutas /api/hoja/ y validaciones", test_rutas_clientes_y_validaciones),
    )
    detalles = []
    pasaron = 0
    for nombre, fn in pruebas:
        try:
            fn()
            pasaron += 1
            detalles.append(f"  OK   | {nombre}")
        except Exception as exc:
            detalles.append(f"  FALLO| {nombre}: {exc}")

    print(f"RESUMEN: {pasaron} de {len(pruebas)} pruebas OK")
    for linea in detalles:
        print(linea)
    return 0 if pasaron == len(pruebas) else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(_correr_resumen())

# -*- coding: utf-8 -*-
"""Pruebas reales de App 3 (Conferencia: Pix Bass, Extracto BB, Abiertos y CSV genérico).

Se puede ejecutar con:
    pytest backend/tests/test_pix.py -s
o directamente con:
    python backend/tests/test_pix.py

La salida empieza con un RESUMEN compacto (<= 60 líneas) con cifras «x de y».
"""

from __future__ import annotations

import datetime
import glob
import io
import os
import sys
from collections import Counter
from pathlib import Path

import openpyxl
import pytest
from fastapi import HTTPException

# Asegurar que backend/ esté en sys.path sin tocar archivos ajenos
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import pix_bb  # noqa: E402


def _asegurar_raiz_ronald() -> Path:
    """Usa BRASILBANCO_RAIZ si está definida; si no, busca RONALD/_drive_noviembre hacia arriba."""
    ronald = pix_bb.obtener_ronald_dir()
    if (ronald / "_drive_noviembre").is_dir():
        return pix_bb.obtener_raiz_proyecto()

    for ancestro in Path(__file__).resolve().parents:
        if (ancestro / "RONALD" / "_drive_noviembre").is_dir():
            os.environ["BRASILBANCO_RAIZ"] = str(ancestro)
            pix_bb.limpiar_caches()
            return ancestro

    pytest.skip(f"No se encontró RONALD/_drive_noviembre desde {ronald}")


def _buscar_bass_archivo(dia: int) -> Path:
    drive_dir = pix_bb.obtener_ronald_dir() / "_drive_noviembre"
    patron = str(drive_dir / f"*[Bb]ass*{dia:02d}-11*.xlsx")
    candidatos = [
        Path(p) for p in sorted(glob.glob(patron))
        if not os.path.basename(p).startswith("~$")
    ]
    assert candidatos, f"No se encontró archivo Bass del día {dia:02d}-11 en {drive_dir}"
    return candidatos[0]


def _obtener_pagador_frecuente_real() -> tuple[str, str]:
    """Obtiene un pagador real con historial limpio (>=3 pagos a un mismo cliente) sin hardcodear datos."""
    ctx = pix_bb._cargar_contexto_bass(incluir_zips=False)
    for r in ctx["registros"]:
        pag = r["pagador"].strip()
        palabras = pag.split()
        if len(palabras) < 2 or not all(w.isalpha() for w in palabras):
            continue
        low = pag.lower()
        if any(k in low for k in ("atm", "dinheiro", "pix", "ted", "tarifa")):
            continue
        pag_n = r["pagador_norm"]
        cnt = ctx["hist_completo"].get(pag_n)
        if not cnt:
            continue
        cli, veces = cnt.most_common(1)[0]
        total = sum(cnt.values())
        if veces >= 3 and veces == total:
            return pag, cli
    raise AssertionError("No se halló un pagador frecuente en Bass noviembre.")


def _imprimir_resumen_noviembre(resultados_dias: dict[int, dict]) -> dict:
    """Imprime un RESUMEN compacto (<= 60 líneas) con métricas «x de y»."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    tot_8 = ac_8 = tot_v = ac_v = tot_gen = ac_gen = 0
    lineas = [
        "=== RESUMEN PRUEBAS APP 3 (PIX BASS / BB / ABIERTOS / CSV) ===",
        f"Raíz de datos: {pix_bb.obtener_raiz_proyecto()}",
        "Etiquetas propuestas vs anotadas a mano (Bass 27, 28 y 30 nov):",
    ]

    for dia in (27, 28, 30):
        data = resultados_dias[dia]
        items = data["items"]
        items_8 = [it for it in items if it["cliente_8_real"] is not None]
        ok_8 = sum(1 for it in items_8 if it["cliente_propuesto"] == it["cliente_8_real"])
        items_v = [it for it in items_8 if it["en_ventana_chat"]]
        ok_v = sum(1 for it in items_v if it["cliente_propuesto"] == it["cliente_8_real"])
        items_g = [it for it in items if it["etiqueta_normalizada"]]
        ok_g = sum(1 for it in items_g if it["coincide_con_manual"] is True)

        tot_8 += len(items_8)
        ac_8 += ok_8
        tot_v += len(items_v)
        ac_v += ok_v
        tot_gen += len(items_g)
        ac_gen += ok_g

        p8 = (100.0 * ok_8 / len(items_8)) if items_8 else 0.0
        pv = (100.0 * ok_v / len(items_v)) if items_v else 0.0
        pg = (100.0 * ok_g / len(items_g)) if items_g else 0.0
        r = data["resumen"]
        lineas.append(
            f"  Día {dia}-11: 8-clientes {ok_8} de {len(items_8)} ({p8:.1f}%) | "
            f"ventana chat {ok_v} de {len(items_v)} ({pv:.1f}%) | "
            f"todos etiquetados {ok_g} de {len(items_g)} ({pg:.1f}%) | "
            f"seguridad ALTA={r['seguridad_alta']} MEDIA={r['seguridad_media']} DUDAS={r['dudosos']}"
        )

    p8_tot = (100.0 * ac_8 / tot_8) if tot_8 else 0.0
    pv_tot = (100.0 * ac_v / tot_v) if tot_v else 0.0
    pg_tot = (100.0 * ac_gen / tot_gen) if tot_gen else 0.0
    lineas.append(
        f"  TOTAL 27/28/30: 8-clientes {ac_8} de {tot_8} ({p8_tot:.1f}%) | "
        f"ventana chat {ac_v} de {tot_v} ({pv_tot:.1f}%) | "
        f"todos etiquetados {ac_gen} de {tot_gen} ({pg_tot:.1f}%)"
    )
    lineas.append("=" * 62)
    print("\n".join(lineas))

    return {
        "ac_8": ac_8,
        "tot_8": tot_8,
        "ac_v": ac_v,
        "tot_v": tot_v,
        "ac_gen": ac_gen,
        "tot_gen": tot_gen,
    }


def test_01_etiquetas_bass_noviembre_27_28_30():
    """Comprueba que proponer_clientes_dia acierta la mayoría de etiquetas reales en 27, 28 y 30 nov."""
    _asegurar_raiz_ronald()

    resultados = {
        dia: pix_bb.proponer_clientes_dia(dia, incluir_zips=True)
        for dia in (27, 28, 30)
    }
    resumen = _imprimir_resumen_noviembre(resultados)

    assert resumen["tot_8"] >= 200, "Se esperaban al menos 200 Pix de los 8 clientes en 27/28/30 nov."
    assert resumen["ac_8"] / resumen["tot_8"] >= 0.65, (
        f"Acierto general en 8 clientes demasiado bajo: {resumen['ac_8']} de {resumen['tot_8']}"
    )
    assert resumen["tot_v"] >= 150, "Se esperaban al menos 150 Pix dentro de ventana real de chat."
    assert resumen["ac_v"] / resumen["tot_v"] >= 0.75, (
        f"Acierto en ventana real de chat demasiado bajo: {resumen['ac_v']} de {resumen['tot_v']}"
    )

    niveles_validos = {"ALTA", "MEDIA", "BAJA", "SIN_PROPUESTA"}
    for dia, data in resultados.items():
        assert data["resumen"]["total"] > 0
        for it in data["items"]:
            assert it["seguridad"] in niveles_validos
            assert isinstance(it["motivo"], str) and len(it["motivo"]) > 0


def test_02_leer_excel_bass_subido():
    """Comprueba lectura directa de bytes de un Bass dd-mm.xlsx real delegando en etiqueta_desde_grupos."""
    _asegurar_raiz_ronald()
    ruta_28 = _buscar_bass_archivo(28)
    contenido = ruta_28.read_bytes()

    registros = pix_bb.leer_bass_excel_bytes(contenido, nombre_archivo=ruta_28.name)
    assert len(registros) >= 100

    res = pix_bb.proponer_clientes_lista_pix(registros, incluir_zips=True, usar_historial_causal=True)
    assert res["resumen"]["total"] == len(registros)
    assert res["resumen"]["con_propuesta"] >= 50
    assert len(res["cuentas"]) >= 2


def test_03_buscador_conferencia_llego_y_cobrado():
    """Comprueba la consulta rápida de Conferencia: ¿ya llegó? ¿ya se cobró?"""
    _asegurar_raiz_ronald()
    dia28 = pix_bb.proponer_clientes_dia(28, incluir_zips=False)
    muestra = next(
        (it for it in dia28["items"] if it["estado_cobro"] == "COBRADO" and it["hora"]),
        None,
    )
    assert muestra is not None, "No se encontró un Pix cobrado con hora en el 28-11."

    res_ok = pix_bb.buscar_pix_conferencia(
        monto=muestra["monto"],
        hora=muestra["hora"],
        fecha="28",
    )
    assert res_ok["llego"] is True
    assert res_ok["ya_cobrado_alguno"] is True
    assert res_ok["total_coincidencias"] >= 1
    assert any(abs(c["monto"] - muestra["monto"]) <= 0.05 for c in res_ok["coincidencias"])

    res_no = pix_bb.buscar_pix_conferencia(monto=999888.77, fecha="28")
    assert res_no["llego"] is False
    assert res_no["semaforo"] == "ROJO"
    assert res_no["coincidencias"] == []


def test_04_extracto_banco_do_brasil_drive_pegado_y_extension():
    """Comprueba lectura del extracto BB del Drive, tabla pegada y formato de la extensión."""
    _asegurar_raiz_ronald()

    bb_mes = pix_bb.obtener_extracto_bb_drive()
    assert bb_mes["resumen"]["total"] >= 500
    assert bb_mes["resumen"]["ya_etiquetados"] >= 400

    pagador_real, cliente_esperado = _obtener_pagador_frecuente_real()
    texto_pegado = "\n".join([
        "Data\tHistorico\tDocumento\tValor",
        "28/11/2026\tSaldo Anterior\t0\t10.000,00 (+)",
        "28/11/2026\tDep Dinheiro ATM\t9988776655\t5.000,00 (+)",
        "28/11/2026\tTarifa Pacote\t11223344\t35,00 (-)",
        f"28/11/2026\tPix - Recebido {pagador_real}\t8877665544\t251,37 C",
    ])
    filas, ignoradas = pix_bb.parsear_tabla_pegada_bb(texto_pegado)
    assert len(filas) == 2
    assert ignoradas >= 3

    res_peg = pix_bb.analizar_depositos_bb(filas, incluir_zips=False, origen="TABLA_PEGADA_BB")
    assert res_peg["resumen"]["total"] == 2
    assert res_peg["items"][0]["monto"] == 5000.0
    assert res_peg["items"][1]["monto"] == 251.37
    assert res_peg["items"][1]["cliente_propuesto"] == cliente_esperado
    assert res_peg["items"][1]["seguridad"] == "ALTA"

    con_doc = next(
        (it for it in bb_mes["items"] if it["doc_id"] and it["estado_cobro"] == "COBRADO"),
        None,
    )
    assert con_doc is not None
    payload_ext = pix_bb.BBExtensionRequest(
        banco="Banco do Brasil - Cuenta 2",
        depositos=[
            pix_bb.BBDepositoExtensionItem(
                fecha=con_doc["fecha"] or "2026-11-16",
                monto=con_doc["monto"],
                descripcion=con_doc["descripcion"] or "Dep Dinheiro ATM",
                id_transaccion_pix=str(con_doc["doc_id"]),
            ),
            pix_bb.BBDepositoExtensionItem(
                fecha="2026-11-30",
                hora="15:40",
                monto=1234.56,
                descripcion="Dep Dinheiro ATM 00001",
            ),
        ],
    )
    res_ext = pix_bb.endpoint_bb_extension(payload_ext)
    assert res_ext["cuenta"] == "Banco do Brasil - Cuenta 2"
    assert res_ext["resumen"]["total"] == 2
    assert res_ext["items"][0]["duplicado_en_bb"] is True
    assert res_ext["items"][0]["estado_cobro"] == "COBRADO"
    assert res_ext["items"][0]["cliente_propuesto"] is not None
    assert res_ext["items"][1]["seguridad"] in {"SIN_PROPUESTA", "BAJA", "MEDIA", "ALTA"}

    ult = pix_bb.endpoint_bb_extension_ultimos()
    assert ult["tiene_envios"] is True
    assert ult["ultimo"]["cuenta"] == "Banco do Brasil - Cuenta 2"
    assert ult["ultimo"]["resumen"]["total"] == 2


def test_05_abiertos_reusando_abiertos_py():
    """Comprueba el armado de abiertos (Pix, BB y día puntual) y sugerencias de cliente."""
    _asegurar_raiz_ronald()
    res = pix_bb.armar_abiertos(tipo="todos", dia="30", incluir_zips=False)
    r = res["resumen"]

    print(
        f"Abiertos Nov -> Pix: {r['pix_total']} (pendientes={r['pix_pendientes']}, "
        f"con_sugerencia={r['pix_con_sugerencia']}, ya_con_cliente={r['pix_ya_con_cliente']}, "
        f"verif={r['pix_en_verif']}) | BB: {r['bb_total']} | Sin etiqueta 30-11: {r['del_dia_total']}"
    )

    assert r["pix_total"] >= 200
    assert r["pix_ya_con_cliente"] >= 20
    assert r["pix_con_sugerencia"] >= 50
    assert r["bb_total"] >= 50
    assert r["del_dia_total"] >= 10


def test_06_lector_csv_generico_y_caso_no_detectable():
    """Comprueba detección automática de columnas fecha/hora/monto/nombre y aviso cuando no puede."""
    _asegurar_raiz_ronald()
    pagador_real, cliente_esperado = _obtener_pagador_frecuente_real()

    csv_a = (
        "Banco Desconocido S.A.\n"
        "Agencia: 0001;Conta: 98765-4\n"
        "\n"
        "Data;Hora;Tipo;Pagador;Valor (R$);Saldo\n"
        f"28/11/2026;14:22;Entrada;{pagador_real};1.251,37;20.000,00\n"
        "11/12/2026;09:15;Entrada;PAGADOR NUEVO TEST;450,00;20.450,00\n"
        "11/12/2026;09:20;Saida;TARIFA PIX;3,50;20.446,50\n"
        "11/12/2026;09:30;Entrada;AJUSTE NEGATIVO;-100,00;20.346,50\n"
    ).encode("utf-8-sig")

    res_a = pix_bb.leer_csv_generico(csv_a, nombre_banco="Banco Prueba", proponer_clientes=True)
    assert res_a["detectado"] is True
    assert res_a["delimitador"] == ";"
    assert res_a["mapeo_detectado"]["fecha"] == "Data"
    assert res_a["mapeo_detectado"]["hora"] == "Hora"
    assert res_a["mapeo_detectado"]["monto"] == "Valor (R$)"
    assert res_a["mapeo_detectado"]["nombre"] == "Pagador"
    assert res_a["entradas_validas"] == 2
    assert res_a["salidas_o_ignoradas"] == 2
    assert res_a["movimientos"][0]["monto"] == 1251.37
    assert res_a["movimientos"][0]["cliente_propuesto"] == cliente_esperado
    assert res_a["movimientos"][1]["fecha"] == "2026-12-11"
    assert res_a["movimientos"][1]["hora"] == "09:15"

    csv_b = (
        "Fecha y Hora,Cliente,Importe\n"
        "2026-11-28 15:10:00,PERSONA EJEMPLO,1250.50\n"
    ).encode("utf-8")
    res_b = pix_bb.leer_csv_generico(csv_b, nombre_banco="Banco B", proponer_clientes=False)
    assert res_b["detectado"] is True
    assert res_b["delimitador"] == ","
    assert res_b["entradas_validas"] == 1
    assert res_b["movimientos"][0]["fecha"] == "2026-11-28"
    assert res_b["movimientos"][0]["hora"] == "15:10"
    assert res_b["movimientos"][0]["monto"] == 1250.50

    csv_c = (
        "ColumnaA;ColumnaB;ColumnaC\n"
        "abc;def;ghi\n"
    ).encode("utf-8")
    res_c = pix_bb.leer_csv_generico(csv_c, nombre_banco="Banco Raro", proponer_clientes=False)
    assert res_c["detectado"] is False
    assert "fecha" in res_c["columnas_faltantes"]
    assert "monto" in res_c["columnas_faltantes"]
    assert res_c["encabezados_encontrados"] == ["ColumnaA", "ColumnaB", "ColumnaC"]
    assert res_c["movimientos"] == []
    assert "No pude detectar" in res_c["error"]


def test_07_router_fastapi_rutas():
    """Comprueba que el router /api/pix/ expone todas las rutas y responde correctamente."""
    _asegurar_raiz_ronald()
    assert pix_bb.router.prefix == "/api/pix"
    rutas = {route.path for route in pix_bb.router.routes}
    esperadas = {
        "/api/pix/resumen",
        "/api/pix/dia/{dia}",
        "/api/pix/bass/subir",
        "/api/pix/buscar",
        "/api/pix/bb",
        "/api/pix/bb/pegar",
        "/api/pix/bb/extension",
        "/api/pix/bb/extension/ultimos",
        "/api/pix/abiertos",
        "/api/pix/csv/leer",
        "/api/pix/csv/texto",
        "/api/pix/conferencia/leer",
        "/api/pix/cruzar-hoja",
    }
    assert esperadas.issubset(rutas), f"Faltan rutas en router: {esperadas - rutas}"

    try:
        from fastapi import FastAPI
        from fastapi.testclient import TestClient

        app_test = FastAPI()
        app_test.include_router(pix_bb.router)
        client = TestClient(app_test)
    except Exception:
        res_r = pix_bb.endpoint_resumen()
        assert 28 in res_r["dias_disponibles"]
        assert len(res_r["fechas_disponibles"]) > 0
        return

    r1 = client.get("/api/pix/resumen")
    assert r1.status_code == 200
    assert 28 in r1.json()["dias_disponibles"]
    assert len(r1.json()["fechas_disponibles"]) > 0

    r2 = client.get("/api/pix/dia/28", params={"incluir_zips": "true"})
    assert r2.status_code == 200
    assert r2.json()["resumen"]["total"] >= 100

    r3 = client.post(
        "/api/pix/csv/texto",
        json={"contenido": "ColX;ColY\n1;2\n", "nombre_banco": "Prueba"},
    )
    assert r3.status_code == 200
    assert r3.json()["detectado"] is False


# =============================================================================
# Pruebas de regresión (Vuelta 2 — cubren cada marca real de SEGUNDA.md)
# =============================================================================


def test_08_regresion_bb_hora_y_saldo_y_cabecera():
    """Regresión Marcas 2.1, 2.3 y 4.4: hora real en BB (str y datetime), cabecera tabulada y columna Saldo."""
    _asegurar_raiz_ronald()

    # Dos eventos de chat el mismo día con el mismo monto exacto a horas distintas: 11:55 (KARINA) y 20:15 (HELIO)
    ctx_sint = {
        "ev_por_dia": {
            (11, 28): [
                {
                    "cliente": "KARINA",
                    "tipo": "txt_rs",
                    "dt_bol": datetime.datetime(2026, 11, 28, 10, 55),
                    "dt_bra_est": datetime.datetime(2026, 11, 28, 11, 55),
                    "monto_rs": 777.33,
                    "monto_bs": None,
                    "tasa_activa": 2.13,
                    "pagador_hint": None,
                    "fuente": "sint_karina",
                },
                {
                    "cliente": "HELIO",
                    "tipo": "txt_rs",
                    "dt_bol": datetime.datetime(2026, 11, 28, 19, 15),
                    "dt_bra_est": datetime.datetime(2026, 11, 28, 20, 15),
                    "monto_rs": 777.33,
                    "monto_bs": None,
                    "tasa_activa": 2.13,
                    "pagador_hint": None,
                    "fuente": "sint_helio",
                },
            ]
        },
        "hist_completo": {},
    }

    # Caso 1: fecha como str + hora="20:10" (extensión). Antes ignoraba hora y fijaba 12:00 -> elegía KARINA!
    prop_str = pix_bb._proponer_cliente_deposito_bb(
        {"fecha": "2026-11-28", "hora": "20:10", "monto": 777.33, "descripcion": "Dep Dinheiro ATM"},
        ctx_sint,
        {},
        {},
    )
    assert prop_str["cliente_propuesto"] == "HELIO"

    # Caso 2: fecha como datetime 00:00 + hora="20:10" (tabla pegada). Antes dejaba 00:00 -> no hallaba a HELIO!
    prop_dt = pix_bb._proponer_cliente_deposito_bb(
        {"fecha": datetime.datetime(2026, 11, 28, 0, 0), "hora": "20:10", "monto": 777.33, "desc": "Dep Dinheiro ATM"},
        ctx_sint,
        {},
        {},
    )
    assert prop_dt["cliente_propuesto"] == "HELIO"

    # Caso 3: tabla pegada con cabecera Data\tHistorico + columna hora + columna Saldo al final
    texto_bb = "\n".join([
        "Data\tHistórico\tDocumento\tValor\tSaldo",
        "28/11/2026\t14:35\tDep Dinheiro ATM\t9988776655\t5.000,00 (+)\t25.000,00 (+)",
    ])
    filas, ignoradas = pix_bb.parsear_tabla_pegada_bb(texto_bb)
    assert ignoradas == 1
    assert len(filas) == 1
    assert filas[0]["monto"] == 5000.0, "Debe tomar Valor (5000), no Saldo (25000)."
    assert filas[0]["hora"] == "14:35"
    assert filas[0]["etiqueta"] == ""


def test_09_regresion_bb_doc_id_int_vs_str():
    """Regresión Marca 2.2: armar_abiertos cruza BB por doc_id aunque llegue como int y bb_por_doc use claves str."""
    _asegurar_raiz_ronald()
    ronald_key = str(pix_bb.obtener_ronald_dir().resolve())
    previo = pix_bb._CTX_ABIERTOS_CACHE.get(ronald_key)
    try:
        pix_bb._CTX_ABIERTOS_CACHE[ronald_key] = {
            "abiertos_pix": [],
            "sin_parsear": [],
            "bass_all": [],
            "ab_bb": [
                {
                    "fila": 1,
                    "fecha": datetime.datetime(2026, 11, 15, 0, 0),
                    "doc_id": 1234567890,  # int intencional
                    "desc": "Dep Dinheiro ATM",
                    "desc_norm": "DEP DINHEIRO ATM",
                    "monto": 3210.0,
                    "etiqueta": "",
                }
            ],
            "bb_all": [
                {
                    "fila": 10,
                    "fecha": datetime.datetime(2026, 11, 16, 0, 0),  # fecha distinta: solo puede cruzar por doc_id
                    "doc_id": "1234567890",  # str
                    "desc": "Dep Dinheiro ATM",
                    "desc_norm": "DEP DINHEIRO ATM",
                    "monto": 3210.0,
                    "etiqueta": "arthur d 16-11",
                }
            ],
        }
        res = pix_bb.armar_abiertos(tipo="bb", incluir_zips=False)
        assert len(res["abiertos_bb"]) == 1
        assert res["abiertos_bb"][0]["estado"] == "YA_CON_CLIENTE"
        assert res["abiertos_bb"][0]["etiqueta_resuelta"] == "arthur d 16-11"
    finally:
        if previo is None:
            pix_bb._CTX_ABIERTOS_CACHE.pop(ronald_key, None)
        else:
            pix_bb._CTX_ABIERTOS_CACHE[ronald_key] = previo


def test_10_regresion_buscador_mes_truncado_y_cobrado_abierto():
    """Regresión Marca 2.4: filtro por mes/año real, conteo previo a truncar y alerta 1 cobrado + abierto."""
    _asegurar_raiz_ronald()

    # 2.4a: buscar un monto real del 28/11 pidiendo 2026-12-28 NO debe devolver registros de noviembre
    dia28 = pix_bb.proponer_clientes_dia(28, incluir_zips=False)
    muestra = dia28["items"][0]
    res_dic = pix_bb.buscar_pix_conferencia(monto=muestra["monto"], fecha="2026-12-28")
    assert res_dic["llego"] is False
    assert res_dic["total_coincidencias"] == 0

    # 2.4b: truncado consistente (total_coincidencias sin truncar vs mostradas == limite)
    res_trunc = pix_bb.buscar_pix_conferencia(fecha="2026-11-28", limite=2)
    assert res_trunc["total_coincidencias"] > 2
    assert res_trunc["mostradas"] == 2
    assert res_trunc["truncado"] is True
    assert len(res_trunc["coincidencias"]) == 2
    assert str(res_trunc["total_coincidencias"]) in res_trunc["estado_resumen"]

    # 2.4c: pago que ya está cobrado en Bass Y todavía aparece en abiertos -> debe avisar YA FUE COBRADO
    ab_res = pix_bb.armar_abiertos(tipo="pix", incluir_zips=False)
    cobrado_en_ab = next((x for x in ab_res["abiertos_pix"] if x["estado"] == "YA_CON_CLIENTE"), None)
    assert cobrado_en_ab is not None
    res_mix = pix_bb.buscar_pix_conferencia(
        monto=cobrado_en_ab["monto"],
        pagador=cobrado_en_ab["pagador"],
        fecha=cobrado_en_ab["fecha"],
    )
    assert res_mix["ya_cobrado_alguno"] is True
    assert res_mix["posible_duplicado"] is True
    assert "cobrado" in res_mix["estado_resumen"].lower()


def test_11_regresion_sin_fechas_fijas_diciembre_y_404_limpio():
    """Regresión Marcas 2.7 y 2.9: soporte a diciembre (sin invertir 11/12) y 404 sin comillas de KeyError."""
    _asegurar_raiz_ronald()

    # _parse_dia_param sin hardcodear noviembre 2026
    assert pix_bb._parse_dia_param("2026-12-05") == (5, datetime.date(2026, 12, 5), True)
    d_dm, f_dm, tm_dm = pix_bb._parse_dia_param("05-12")
    assert (d_dm, f_dm.month, tm_dm) == (5, 12, True)
    assert pix_bb._parse_dia_param("28") == (28, None, False)

    # Excel Bass de diciembre con fecha 11/12/2026 (antes se invertía a 12/11/2026 o se ignoraba -12)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "nexus"
    ws.append(["MARIA DICIEMBRE", datetime.datetime(2026, 12, 5, 10, 30), 1500.0, "helio"])
    ws.append(["JOAO ONCE DICIEMBRE", datetime.datetime(2026, 12, 11, 11, 45), 820.5, "karina"])
    buf = io.BytesIO()
    wb.save(buf)

    regs_dic = pix_bb.leer_bass_excel_bytes(buf.getvalue(), nombre_archivo="bass 05-12.xlsx")
    assert len(regs_dic) == 2
    assert regs_dic[0]["dt"].month == 12 and regs_dic[0]["dt"].day == 5
    assert regs_dic[1]["dt"].month == 12 and regs_dic[1]["dt"].day == 11

    # HTTP 404 limpio (sin comillas simples de KeyError ni corchetes de lista Python cruda)
    with pytest.raises(HTTPException) as exc_info:
        pix_bb.endpoint_pix_dia("2026-12-25")
    assert exc_info.value.status_code == 404
    det = exc_info.value.detail
    assert not det.startswith("'") and not det.endswith("'")
    assert "[" not in det


def test_12_regresion_csv_negativos_y_sufijos():
    """Regresión Marca 2.5: todos los formatos negativos/débito en CSV se descartan y los créditos entran exactos."""
    _asegurar_raiz_ronald()

    csv_bytes = (
        "Data;Hora;Pagador;Valor\n"
        "02/12/2026;10:00;SALIDA 1;R$ -100,00\n"
        "02/12/2026;10:05;SALIDA 2;-R$ 150,00\n"
        "02/12/2026;10:10;SALIDA 3;(250,00)\n"
        "02/12/2026;10:15;SALIDA 4;300,00-\n"
        "02/12/2026;10:20;SALIDA 5;400,00D\n"
        "02/12/2026;10:25;SALIDA 6;450,00 D\n"
        "02/12/2026;10:30;SALIDA 7;500,00 (-)\n"
        "02/12/2026;11:00;ENTRADA 1;1.251,37 C\n"
        "02/12/2026;11:05;ENTRADA 2;R$ 800,50 (+)\n"
        "02/12/2026;11:10;ENTRADA 3;99.95\n"
    ).encode("utf-8")

    res = pix_bb.leer_csv_generico(csv_bytes, nombre_banco="Banco Formatos", proponer_clientes=False)
    assert res["detectado"] is True
    assert res["entradas_validas"] == 3
    assert res["salidas_o_ignoradas"] == 7
    assert [m["monto"] for m in res["movimientos"]] == [1251.37, 800.50, 99.95]


def test_13_regresion_cruzar_hoja_cruce_cliente_py():
    """Regresión Marcas 1.2 y 3.1: /api/pix/cruzar-hoja conectado a cruce_cliente.py vía subprocess."""
    _asegurar_raiz_ronald()
    ronald_dir = pix_bb.obtener_ronald_dir()
    hojas = sorted(glob.glob(str(ronald_dir / "*YANAILDE*28.11*.xlsx")))
    if not hojas:
        hojas = sorted(glob.glob(str(ronald_dir / "_whatsapp_excel" / "nov" / "*YANAILDE*28.11*.xlsx")))

    # Rechazo de ruta fuera de RONALD/
    with pytest.raises(HTTPException) as exc_perm:
        pix_bb.endpoint_cruzar_hoja(
            pix_bb.CruceHojaRequest(patron_etiqueta="yanailde", ruta_hoja="../backend/pix_bb.py")
        )
    assert exc_perm.value.status_code == 403

    if hojas:
        res = pix_bb.endpoint_cruzar_hoja(
            pix_bb.CruceHojaRequest(patron_etiqueta="yanailde", ruta_hoja=hojas[0])
        )
        assert res["ok"] is True
        assert isinstance(res["en_hoja_no_drive"], list)
        assert isinstance(res["en_drive_no_hoja"], list)
        assert len(res["salida"]) >= 3


def test_14_regresion_frontend_sin_hardcodeo_noviembre_y_miles():
    """Regresión Marcas 2.7, 2.11 y Vuelta 3: sin fechas fijas, miles '1.500' -> 1500 y estados NO ENTRÓ / DUPLICADO / POR CONFIRMAR."""
    pwa_dir = BACKEND_DIR.parent / "frontend_pwa"
    html = (pwa_dir / "pix.html").read_text(encoding="utf-8")
    js = (pwa_dir / "pix.js").read_text(encoding="utf-8")

    assert "30 de noviembre" not in html
    assert "/11/2026" not in js
    assert "fechas_disponibles" in js
    assert r"^\d{1,3}(?:\.\d{3})+$" in js
    assert "/api/pix/bb/extension/ultimos" in js
    assert "/api/pix/conferencia/leer" in js
    assert "NO ENTRÓ" in js
    assert "DUPLICADO" in js
    assert "POR CONFIRMAR" in js


def test_15_marcas_conferencia_x_2_monto_y_ambigua():
    """Vuelta 3 (regla Romer/Nicol): «x» = NO ENTRÓ, «2» = DUPLICADO, «2» en monto SÍ suma, ambiguo = POR CONFIRMAR."""
    _asegurar_raiz_ronald()

    texto_lista = "\n".join([
        "x R$ 500,00",                     # 0: marca x al inicio -> NO ENTRÓ (no suma)
        "02/12 MARIA SILVA 300,00 X",      # 1: marca X al final -> NO ENTRÓ (no suma)
        "2 R$ 400,00",                     # 2: marca 2 al inicio -> DUPLICADO (no suma)
        "R$ 150,00 2",                     # 3: marca 2 al final -> DUPLICADO (no suma)
        "R$ 200,00",                       # 4: 2 es parte del monto -> OK (sí suma 200.0)
        "2.250,00",                        # 5: 2 es parte del monto -> OK (sí suma 2250.0)
        "R$ 2,00",                         # 6: monto explícito R$ 2,00 -> OK (sí suma 2.0)
        "2 500",                           # 7: ambiguo (¿2.500 o marca 2 + 500?) -> POR CONFIRMAR (no suma)
        "MARIA SILVA 2",                   # 8: ambiguo (¿marca 2 sin monto o R$ 2?) -> POR CONFIRMAR (no suma)
        "2 2",                             # 9: ambiguo -> POR CONFIRMAR (no suma)
        "x 2 R$ 100,00",                   # 10: marcas contradictorias x y 2 -> POR CONFIRMAR (no suma)
    ])

    res = pix_bb.endpoint_conferencia_leer(
        pix_bb.ConferenciaListaRequest(texto=texto_lista, proponer_clientes=False)
    )
    items = res["items"]
    r = res["resumen"]

    assert len(items) == 11

    # 1. Líneas con x / X -> NO ENTRÓ y no cuentan en total
    assert items[0]["estado_conferencia"] == "NO ENTRÓ"
    assert items[0]["cuenta_en_total"] is False
    assert items[0]["monto"] == 500.0
    assert items[1]["estado_conferencia"] == "NO ENTRÓ"
    assert items[1]["cuenta_en_total"] is False
    assert items[1]["monto"] == 300.0

    # 2. Líneas con 2 como marca separada -> DUPLICADO y no cuentan en total
    assert items[2]["estado_conferencia"] == "DUPLICADO"
    assert items[2]["cuenta_en_total"] is False
    assert items[2]["monto"] == 400.0
    assert items[3]["estado_conferencia"] == "DUPLICADO"
    assert items[3]["cuenta_en_total"] is False
    assert items[3]["monto"] == 150.0

    # 3. Líneas cuyo monto contiene «2» -> OK y SÍ suman al total
    assert items[4]["estado_conferencia"] == "OK"
    assert items[4]["cuenta_en_total"] is True
    assert items[4]["monto"] == 200.0
    assert items[5]["estado_conferencia"] == "OK"
    assert items[5]["cuenta_en_total"] is True
    assert items[5]["monto"] == 2250.0
    assert items[6]["estado_conferencia"] == "OK"
    assert items[6]["cuenta_en_total"] is True
    assert items[6]["monto"] == 2.0

    # 4. Líneas ambiguas -> POR CONFIRMAR, se muestran y NO suman
    for idx_amb in (7, 8, 9, 10):
        assert items[idx_amb]["estado_conferencia"] == "POR CONFIRMAR"
        assert items[idx_amb]["cuenta_en_total"] is False

    # Total suma SOLO las 3 líneas válidas: 200.0 + 2250.0 + 2.0 = 2452.0
    assert r["validos"] == 3
    assert r["no_entro"] == 2
    assert r["duplicados"] == 2
    assert r["por_confirmar"] == 4
    assert r["total_reales"] == 2452.0

    # También en tabla pegada del Banco do Brasil: x y 2 excluidos del total, R$ 200,00 sí suma
    texto_bb = "\n".join([
        "x 02/12/2026\tDep Dinheiro ATM\t11111111\t500,00 (+)",
        "02/12/2026\tDep Dinheiro ATM\t22222222\t300,00 (+)\t2",
        "02/12/2026\tDep Dinheiro ATM\t33333333\t200,00 (+)",
        "2 500",
    ])
    filas_bb, _ = pix_bb.parsear_tabla_pegada_bb(texto_bb)
    res_bb = pix_bb.analizar_depositos_bb(filas_bb, incluir_zips=False, origen="TABLA_PEGADA_BB")
    assert [it["estado_conferencia"] for it in res_bb["items"]] == [
        "NO ENTRÓ",
        "DUPLICADO",
        "OK",
        "POR CONFIRMAR",
    ]
    assert res_bb["resumen"]["total_reales"] == 200.0
    assert res_bb["resumen"]["no_entro"] == 1
    assert res_bb["resumen"]["duplicados"] == 1
    assert res_bb["resumen"]["por_confirmar"] == 1


if __name__ == "__main__":
    _asegurar_raiz_ronald()
    pruebas = [
        test_01_etiquetas_bass_noviembre_27_28_30,
        test_02_leer_excel_bass_subido,
        test_03_buscador_conferencia_llego_y_cobrado,
        test_04_extracto_banco_do_brasil_drive_pegado_y_extension,
        test_05_abiertos_reusando_abiertos_py,
        test_06_lector_csv_generico_y_caso_no_detectable,
        test_07_router_fastapi_rutas,
        test_08_regresion_bb_hora_y_saldo_y_cabecera,
        test_09_regresion_bb_doc_id_int_vs_str,
        test_10_regresion_buscador_mes_truncado_y_cobrado_abierto,
        test_11_regresion_sin_fechas_fijas_diciembre_y_404_limpio,
        test_12_regresion_csv_negativos_y_sufijos,
        test_13_regresion_cruzar_hoja_cruce_cliente_py,
        test_14_regresion_frontend_sin_hardcodeo_noviembre_y_miles,
        test_15_marcas_conferencia_x_2_monto_y_ambigua,
    ]
    pasadas = 0
    for fn in pruebas:
        fn()
        pasadas += 1
    print(f"RESULTADO FINAL: {pasadas} de {len(pruebas)} pruebas OK.")

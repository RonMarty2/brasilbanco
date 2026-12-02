# -*- coding: utf-8 -*-
"""Pruebas sin red para comun.py y exportar_dia.py.

1. Pruebas unitarias de utilidades (normalizar_grupo, fechas, horas, pre-plain-text, deduplicación).
2. Prueba de integración real (solo lectura de cierre_01-12\\LIDIANE\\chat\\):
   - Construye un mensajes.jsonl + 01-12/media/<hora>_<id>.<ext> en carpeta temporal.
   - Ejecuta exportar_dia.py 01-12 LIDIANE.
   - Ejecuta RONALD\\_analisis\\llenar_caixa.py SIN MODIFICARLO sobre el .zip original
     y sobre el .zip exportado por exportar_dia.py.
   - Verifica 11/11 pedidos idénticos y F65 = 181.475,02 (dif 0,00 Bs) contra Sibie.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RONALD = AQUI.parent
ANALISIS = RONALD / "_analisis"
LLENAR_CAIXA = ANALISIS / "llenar_caixa.py"

LIDIANE_CHAT_DIR = Path(r"C:\Users\lmigu\brasil_fotos_local\cierre_01-12\LIDIANE\chat")
LIDIANE_SIBIE_XLSX = Path(r"C:\Users\lmigu\brasil_fotos_local\cierre_01-12\LIDIANE\sibie\LIDIANE 01.12.2026.xlsx")

if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

from comun import (  # noqa: E402
    agregar_mensajes_jsonl,
    cargar_estado,
    es_excel_operadora,
    es_mensaje_saldo_operadora,
    fecha_desde_excel_operadora,
    guardar_estado,
    hora_segura_archivo,
    id_corto,
    normalizar_grupo,
    normalizar_hora_24,
    parsear_fecha_flexible,
    parsear_pre_plain_text,
)
from exportar_dia import exportar_dia  # noqa: E402


def probar_utilidades() -> None:
    assert normalizar_grupo("📍LIDIANE - NC VARGAS") == "LIDIANE"
    assert normalizar_grupo("🪶FERNANDA MARIA - NC VARGAS") == "FERNANDA_MARIA"
    assert normalizar_grupo("JOSÉ ALBERTO - NC VARGAS") == "JOSE_ALBERTO"
    assert normalizar_grupo("JAPA 💴- NC VARGAS") == "JAPA"
    assert normalizar_hora_24("2:38 p. m.") == "14:38"
    assert normalizar_hora_24("12:05 a. m.") == "00:05"
    assert normalizar_hora_24("11:47") == "11:47"
    assert parsear_fecha_flexible("AYER", referencia=datetime.date(2026, 12, 1)) == datetime.date(2026, 11, 30)
    assert parsear_fecha_flexible("1/12/2026") == datetime.date(2026, 12, 1)
    f, h, a = parsear_pre_plain_text("[11:47, 1/12/2026] +591 73648129: ")
    assert (f, h, a) == ("01/12/2026", "11:47", "+591 73648129")
    assert es_excel_operadora("LIDIANE 01.12.2026.xlsx") is True
    assert es_excel_operadora("Comprovante_20261201_095111.pdf") is False
    assert fecha_desde_excel_operadora("LIDIANE 01.12.2026.xlsx") == datetime.date(2026, 12, 1)
    assert fecha_desde_excel_operadora("LIDIANE 301126.xlsx") == datetime.date(2026, 11, 30)
    assert es_mensaje_saldo_operadora("Helio", "Devemos 181.475,02") is True
    assert es_mensaje_saldo_operadora("PAGAMENTOS 🚀", "Saldo 100") is False

    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        est = cargar_estado(td)
        est["grupos"]["LIDIANE"] = {"ultimo_id": "abc"}
        guardar_estado(td, est)
        assert cargar_estado(td)["grupos"]["LIDIANE"]["ultimo_id"] == "abc"

        jl = td / "LIDIANE" / "mensajes.jsonl"
        n1 = agregar_mensajes_jsonl(jl, [{"id": "m1", "texto": "hola"}, {"id": "m2", "texto": "chau"}])
        n2 = agregar_mensajes_jsonl(jl, [{"id": "m2", "texto": "duplicado"}, {"id": "m3", "texto": "nuevo"}])
        assert n1 == 2 and n2 == 1
    print("[OK] Pruebas unitarias de comun.py pasadas.")


def convertir_export_movil_a_jsonl(
    chat_dir: Path,
    wa_vivo_dir: Path,
    grupo: str = "LIDIANE",
) -> int:
    """Lee (SOLO LECTURA) el chat exportado de LIDIANE y construye un wa_vivo realista
    con mensajes.jsonl + <dd-mm>/media/<hora>_<id>.<ext> (exactamente como lector_wa.py)."""
    txt_files = list(chat_dir.glob("*.txt"))
    assert txt_files, f"No hay .txt en {chat_dir}"
    raw_lines = txt_files[0].read_text(encoding="utf-8").replace("\u200e", "").splitlines()

    rx = re.compile(r"^(\d+/\d+/\d{4}), (\d\d:\d\d) - ([^:]+): (.*)$")
    parsed: list[list[str]] = []
    for ln in raw_lines:
        m = rx.match(ln)
        if m:
            parsed.append(list(m.groups()))
        elif parsed:
            parsed[-1][3] += "\n" + ln

    # Tomar varios días (28/11 al 01/12) para verificar que exportar_dia recorta SOLO el 01-12
    grupo_dir = wa_vivo_dir / grupo
    registros = []
    for idx, (f_str, h_str, autor, cuerpo) in enumerate(parsed):
        dt = datetime.datetime.strptime(f_str, "%d/%m/%Y").date()
        if dt < datetime.date(2026, 11, 28):
            continue
        dd_mm = dt.strftime("%d-%m")
        msg_id = f"false_120363000000@g.us_3EB0TEST{idx:06d}"

        lineas = cuerpo.splitlines()
        primera = lineas[0] if lineas else ""
        adj = re.match(r"^(.+?\.(?:jpg|jpeg|png|pdf|xlsx)) \(archivo adjunto\)$", primera.strip(), re.I)

        media_rel = None
        operadora_rel = None
        media_orig = None
        tipo = "texto"
        texto = cuerpo

        if adj:
            orig_name = adj.group(1)
            media_orig = orig_name
            ext = Path(orig_name).suffix.lower().lstrip(".")
            texto = "\n".join(lineas[1:]) if len(lineas) > 1 else ""

            if es_excel_operadora(orig_name):
                tipo = "excel_operadora"
                op_dir = grupo_dir / dd_mm / "operadora"
                op_dir.mkdir(parents=True, exist_ok=True)
                origen_xls = LIDIANE_SIBIE_XLSX if (dd_mm == "01-12" and LIDIANE_SIBIE_XLSX.exists()) else (chat_dir / orig_name)
                if origen_xls.exists():
                    shutil.copy2(origen_xls, op_dir / orig_name)
                    operadora_rel = f"{dd_mm}/operadora/{orig_name}"
            else:
                tipo = "pdf" if ext == "pdf" else "imagen"
                origen_archivo = chat_dir / orig_name
                if origen_archivo.exists():
                    media_dir = grupo_dir / dd_mm / "media"
                    media_dir.mkdir(parents=True, exist_ok=True)
                    nuevo_nombre = f"{hora_segura_archivo(h_str)}_{id_corto(msg_id)}.{ext}"
                    shutil.copy2(origen_archivo, media_dir / nuevo_nombre)
                    media_rel = f"{dd_mm}/media/{nuevo_nombre}"
        elif "Se eliminó este mensaje" in cuerpo:
            tipo = "eliminado"

        es_saldo_op = es_mensaje_saldo_operadora(autor, texto)
        if es_saldo_op:
            agregar_mensajes_jsonl(
                grupo_dir / dd_mm / "operadora" / "saldos_operadora.jsonl",
                [
                    {
                        "id": msg_id,
                        "fecha": dt.strftime("%d/%m/%Y"),
                        "hora": h_str,
                        "autor": autor,
                        "texto": texto,
                        "ts_captura": "2026-12-01T22:00:00",
                    }
                ],
            )

        registros.append(
            {
                "id": msg_id,
                "fecha": dt.strftime("%d/%m/%Y"),
                "hora": h_str,
                "autor": autor,
                "texto": texto,
                "tipo": tipo,
                "media": media_rel,
                "operadora_archivo": operadora_rel,
                "media_orig": media_orig,
                "es_saldo_operadora": es_saldo_op,
                "ts_captura": "2026-12-01T22:00:00",
            }
        )

    n = agregar_mensajes_jsonl(grupo_dir / "mensajes.jsonl", registros)
    return n


def correr_llenar_caixa(cliente_etiqueta: str, zip_path: Path, real_xlsx: Path) -> str:
    cmd = [
        sys.executable,
        str(LLENAR_CAIXA),
        f"{cliente_etiqueta} - NC VARGAS.txt",
        "01/12/2026",
        "--chatpix",
        str(zip_path),
        "--real",
        str(real_xlsx),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    # Limpiar el archivo temporal de salida creado por llenar_caixa en RONALD/_analisis
    out_xlsx = ANALISIS / f"CAIXA_{cliente_etiqueta}_01.12.2026_CIEGAS.xlsx"
    if out_xlsx.exists():
        out_xlsx.unlink()
    return res.stdout


def extraer_metricas(salida: str) -> dict[str, str]:
    datos: dict[str, str] = {}
    for ln in salida.splitlines():
        if ln.startswith("precio cliente"):
            datos["resumen"] = ln.strip()
        elif ln.startswith("REAL: pedidos"):
            datos["real_pedidos"] = ln.strip()
        elif ln.startswith("REAL: taxas"):
            datos["real_taxas"] = ln.strip()
    return datos


def probar_integracion_lidiane() -> None:
    assert LIDIANE_CHAT_DIR.exists(), f"Falta {LIDIANE_CHAT_DIR}"
    assert LIDIANE_SIBIE_XLSX.exists(), f"Falta {LIDIANE_SIBIE_XLSX}"
    assert LLENAR_CAIXA.exists(), f"Falta {LLENAR_CAIXA}"

    with tempfile.TemporaryDirectory(prefix="wa_vivo_test_") as tmp:
        td = Path(tmp)
        wa_vivo_tmp = td / "wa_vivo"
        orig_zip = td / "LIDIANE_ORIG.zip"

        # 1) Armar zip baseline desde cierre_01-12/LIDIANE/chat (SOLO LECTURA)
        with zipfile.ZipFile(orig_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for item in LIDIANE_CHAT_DIR.iterdir():
                if item.is_file():
                    zf.write(item, arcname=item.name)

        # 2) Armar mensajes.jsonl + media con formato <hora>_<id>.<ext> y correr exportar_dia.py
        total_jsonl = convertir_export_movil_a_jsonl(LIDIANE_CHAT_DIR, wa_vivo_tmp, grupo="LIDIANE")
        info = exportar_dia(dia_arg="01-12", grupo_arg="LIDIANE", datos_dir=wa_vivo_tmp, anio=2026)
        exp_zip = Path(info["zip_path"])
        exp_txt = Path(info["txt_path"])

        print(f"mensajes.jsonl de prueba: {total_jsonl} mensajes (28/11-01/12)")
        print(
            f"exportar_dia 01-12 LIDIANE -> {info['mensajes_exportados']} mensajes, "
            f"{info['media_empaquetada']} adjuntos, "
            f"{info['omitidos_excel_operadora']} excel operadora omitidos"
        )
        print(f"TXT exportado: {exp_txt.name} ({exp_txt.stat().st_size} bytes)")

        # Verificar separación de operadora/ vs media/ y ausencia total de .xlsx en .txt y .zip
        op_dir = wa_vivo_tmp / "LIDIANE" / "01-12" / "operadora"
        media_dir = wa_vivo_tmp / "LIDIANE" / "01-12" / "media"
        assert (op_dir / "LIDIANE 01.12.2026.xlsx").exists(), "Falta .xlsx en operadora/"
        assert (op_dir / "saldos_operadora.jsonl").exists(), "Falta saldos_operadora.jsonl en operadora/"
        assert not any(p.suffix.lower() in (".xlsx", ".xls") for p in media_dir.iterdir()), "Hay .xlsx en media/"
        txt_contenido = exp_txt.read_text(encoding="utf-8")
        assert ".xlsx" not in txt_contenido.lower(), "exportar_dia incluyó un .xlsx en el .txt"
        with zipfile.ZipFile(exp_zip, "r") as zf:
            assert not any(n.lower().endswith((".xlsx", ".xls")) for n in zf.namelist()), "Hay .xlsx en el .zip"
        assert info["omitidos_excel_operadora"] >= 2, info
        print("[OK] Separación operadora/ verificada: .xlsx y saldos en operadora/, 0 .xlsx en media/, .txt y .zip.")

        # 3) Correr llenar_caixa.py SIN CAMBIOS sobre ambos zips
        out_orig = correr_llenar_caixa("LIDIANE_TEST_ORIG", orig_zip, LIDIANE_SIBIE_XLSX)
        out_exp = correr_llenar_caixa("LIDIANE_TEST_EXP", exp_zip, LIDIANE_SIBIE_XLSX)

        m_orig = extraer_metricas(out_orig)
        m_exp = extraer_metricas(out_exp)

        print("\n--- Salida llenar_caixa (ORIGINAL) ---")
        print(out_orig.strip())
        print("\n--- Salida llenar_caixa (EXPORTADO POR exportar_dia.py) ---")
        print(out_exp.strip())

        assert m_orig == m_exp, f"Diferencia entre original y exportado:\nORIG={m_orig}\nEXP={m_exp}"
        assert "pedidos 11 | acertados 11 | me faltaron {} | sobraron {}" in m_exp["real_pedidos"], m_exp
        assert "SD ONTEM 71615.02 | total calculado 181475.02 | saldo que el cliente escribió esa noche 181475.02" in m_exp["resumen"], m_exp

    print("\n[OK] Integración LIDIANE 01-12 EXACTA: 11/11 pedidos, SD ONTEM 71.615,02, F65 181.475,02 = Sibie (dif 0,00 Bs).")


if __name__ == "__main__":
    probar_utilidades()
    probar_integracion_lidiane()

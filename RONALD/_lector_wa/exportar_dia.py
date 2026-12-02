# -*- coding: utf-8 -*-
"""Exporta un día operativo desde wa_vivo\\<GRUPO>\\mensajes.jsonl al formato exacto
de «Exportar chat» del celular, compatible sin cambios con RONALD\\_analisis\\llenar_caixa.py.

Ventana del día <dd-mm>:
- Desde el cierre anterior («encerrando nossas operações» / «encerrando» del día previo)
  inclusive, para conservar el saldo de anoche (Debemos/Devemos/Saldo),
- Hasta el cierre de hoy (y mensajes de saldo/cierre de esa misma noche de <dd-mm>).

Uso:
  python exportar_dia.py 01-12 LIDIANE
  python exportar_dia.py 01-12 LIDIANE --anio 2026 --datos C:\\Users\\lmigu\\brasil_fotos_local\\wa_vivo
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

from comun import (  # noqa: E402
    DEFAULT_DATOS_DIR,
    es_excel_operadora,
    formatear_fecha_export,
    normalizar_grupo,
    normalizar_hora_24,
    parsear_fecha_flexible,
)


def parsear_dd_mm(dia_arg: str, anio: int | None = None) -> datetime.date:
    s = dia_arg.strip()
    # dd-mm-yyyy o dd/mm/yyyy
    m_full = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", s)
    if m_full:
        return datetime.date(int(m_full.group(3)), int(m_full.group(2)), int(m_full.group(1)))
    # dd-mm o dd/mm
    m_corto = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})", s)
    if m_corto:
        y = anio if anio is not None else datetime.date.today().year
        return datetime.date(y, int(m_corto.group(2)), int(m_corto.group(1)))
    raise ValueError(f"Formato de día no válido: {dia_arg!r}. Usa dd-mm (ej. 01-12) o dd-mm-aaaa.")


def cargar_mensajes(jsonl_path: Path) -> list[dict[str, Any]]:
    if not jsonl_path.exists():
        raise FileNotFoundError(f"No existe {jsonl_path}")
    msgs: list[dict[str, Any]] = []
    with jsonl_path.open("r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            obj = json.loads(linea)
            dt = parsear_fecha_flexible(str(obj.get("fecha", "")))
            obj["_date"] = dt
            obj["_hora"] = normalizar_hora_24(str(obj.get("hora", "00:00")))
            msgs.append(obj)
    return msgs


def _es_encerrando(msg: dict[str, Any]) -> bool:
    txt = (msg.get("texto") or "").lower()
    return "encerrando" in txt


def _es_saldo_madrugada(msg: dict[str, Any]) -> bool:
    txt = msg.get("texto") or ""
    autor = (msg.get("autor") or "")
    if autor.startswith("PAGAMENTOS"):
        return False
    return bool(re.search(r"(?i)(?:saldo|de[bv]emos)\s*[\d.,]+|[\d.,]+\s*de[bv]emos", txt))


def seleccionar_ventana_dia(msgs: list[dict[str, Any]], objetivo: datetime.date) -> list[dict[str, Any]]:
    """Recorta desde el cierre anterior ('encerrando') hasta el cierre de hoy (incluido saldo nocturno)."""
    if not msgs:
        return []

    ayer = objetivo - datetime.timedelta(days=1)
    manana = objetivo + datetime.timedelta(days=1)

    # 1) Buscar el último 'encerrando' estrictamente anterior a `objetivo`
    idx_inicio: int | None = None
    for i, m in enumerate(msgs):
        d = m.get("_date")
        if d is not None and d < objetivo and _es_encerrando(m):
            idx_inicio = i

    # Fallback si no hubo mensaje 'encerrando' previo en el jsonl:
    # tomar saldo de ayer si existe, o primer mensaje de hoy
    if idx_inicio is None:
        for i, m in enumerate(msgs):
            d = m.get("_date")
            if d == ayer and m.get("_hora", "00:00") >= "19:00":
                idx_inicio = i
                break
    if idx_inicio is None:
        for i, m in enumerate(msgs):
            if m.get("_date") == objetivo:
                idx_inicio = i
                break
    if idx_inicio is None:
        return []

    # 2) Incluir hasta el fin de `objetivo` (incluyendo cierre de hoy y saldo/xlsx nocturno)
    #    y opcionalmente un saldo de madrugada (<09:00 de mañana antes de 'Bom dia')
    seleccion: list[dict[str, Any]] = []
    for m in msgs[idx_inicio:]:
        d = m.get("_date")
        if d is None:
            continue
        if d < objetivo:
            seleccion.append(m)
        elif d == objetivo:
            seleccion.append(m)
        elif d == manana and m.get("_hora", "99:99") < "09:00":
            if "bom dia" in (m.get("texto") or "").lower():
                break
            if _es_saldo_madrugada(m):
                seleccion.append(m)
            else:
                break
        else:
            break

    return seleccion


def resolver_ruta_media(grupo_dir: Path, dd_mm: str, media_val: str | None) -> Path | None:
    if not media_val:
        return None
    p = Path(media_val)
    if p.is_absolute() and p.exists():
        return p
    cand1 = grupo_dir / media_val
    if cand1.exists():
        return cand1
    cand2 = grupo_dir / dd_mm / "media" / p.name
    if cand2.exists():
        return cand2
    return None


def formatear_mensaje_whatsapp(msg: dict[str, Any], nombre_archivo_media: str | None) -> str:
    """Formatea un mensaje en el formato exacto de WhatsApp Exportar chat:
    'd/m/yyyy, HH:MM - Autor: cuerpo'
    """
    fecha_exp = formatear_fecha_export(str(msg.get("fecha", "")))
    hora = msg.get("_hora") or normalizar_hora_24(str(msg.get("hora", "00:00")))
    autor = str(msg.get("autor") or "Desconocido").replace(":", " ").strip()
    texto = str(msg.get("texto") or "")
    tipo = str(msg.get("tipo") or "texto")

    if nombre_archivo_media:
        cuerpo = f"{nombre_archivo_media} (archivo adjunto)"
        if texto.strip():
            cuerpo = f"{cuerpo}\n{texto}"
    elif tipo in ("imagen", "pdf", "documento", "audio", "sticker") and not texto.strip():
        cuerpo = "<Multimedia omitido>"
    else:
        cuerpo = texto

    return f"{fecha_exp}, {hora} - {autor}: {cuerpo}"


def exportar_dia(
    dia_arg: str,
    grupo_arg: str,
    datos_dir: Path = DEFAULT_DATOS_DIR,
    anio: int | None = None,
    salida_dir: Path | None = None,
    crear_zip: bool = True,
) -> dict[str, Any]:
    objetivo = parsear_dd_mm(dia_arg, anio=anio)
    dd_mm = objetivo.strftime("%d-%m")
    grupo = normalizar_grupo(grupo_arg)

    grupo_dir = datos_dir / grupo
    jsonl_path = grupo_dir / "mensajes.jsonl"
    msgs = cargar_mensajes(jsonl_path)
    ventana = seleccionar_ventana_dia(msgs, objetivo)

    destino_dir = salida_dir if salida_dir is not None else (grupo_dir / dd_mm)
    destino_dir.mkdir(parents=True, exist_ok=True)

    txt_nombre = f"{grupo} - NC VARGAS.txt"
    txt_path = destino_dir / txt_nombre

    lineas_out: list[str] = []
    adjuntos_para_zip: dict[str, Path] = {}
    omitidos_operadora = 0

    for m in ventana:
        # Regla AGREGADO (01-12): los .xlsx de cierre de las operadoras son SOLO REFERENCIA
        # en <dd-mm>/operadora/ y NUNCA entran al .txt ni al .zip que lee llenar_caixa.py.
        tipo_m = str(m.get("tipo") or "texto")
        if (
            tipo_m == "excel_operadora"
            or m.get("operadora_archivo")
            or es_excel_operadora(m.get("media_orig"))
            or es_excel_operadora(m.get("media"))
            or re.search(r"\.xlsx?\b", str(m.get("texto") or ""), re.IGNORECASE)
        ):
            omitidos_operadora += 1
            continue

        media_path = resolver_ruta_media(grupo_dir, dd_mm, m.get("media"))
        nombre_en_chat: str | None = None
        if media_path is not None and not es_excel_operadora(media_path.name):
            nombre_en_chat = media_path.name
            adjuntos_para_zip[nombre_en_chat] = media_path
        lineas_out.append(formatear_mensaje_whatsapp(m, nombre_en_chat))

    contenido_txt = "\n".join(lineas_out) + ("\n" if lineas_out else "")
    txt_path.write_text(contenido_txt, encoding="utf-8")

    zip_path: Path | None = None
    if crear_zip:
        zip_path = destino_dir / f"{grupo}_{dd_mm}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(txt_nombre, contenido_txt.encode("utf-8"))
            for nombre_zip, ruta_real in adjuntos_para_zip.items():
                zf.write(ruta_real, arcname=nombre_zip)

    return {
        "grupo": grupo,
        "fecha": objetivo.strftime("%d/%m/%Y"),
        "dd_mm": dd_mm,
        "mensajes_exportados": len(lineas_out),
        "omitidos_excel_operadora": omitidos_operadora,
        "media_empaquetada": len(adjuntos_para_zip),
        "txt_path": str(txt_path),
        "zip_path": str(zip_path) if zip_path else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Exporta un día desde wa_vivo/<GRUPO>/mensajes.jsonl al formato de llenar_caixa.py."
    )
    parser.add_argument("dia", help="Día a exportar en formato dd-mm (ej. 01-12) o dd-mm-aaaa.")
    parser.add_argument("grupo", help="Nombre del grupo (ej. LIDIANE).")
    parser.add_argument("--anio", type=int, default=None, help="Año si solo se pasa dd-mm (default: año actual).")
    parser.add_argument("--datos", default=str(DEFAULT_DATOS_DIR), help=f"Carpeta wa_vivo (default: {DEFAULT_DATOS_DIR}).")
    parser.add_argument("--salida", default=None, help="Carpeta destino del .txt y .zip (default: wa_vivo/<GRUPO>/<dd-mm>/).")
    parser.add_argument("--sin-zip", action="store_true", help="Generar solo el .txt sin empaquetar el .zip con media.")

    args = parser.parse_args(argv)
    res = exportar_dia(
        dia_arg=args.dia,
        grupo_arg=args.grupo,
        datos_dir=Path(args.datos),
        anio=args.anio,
        salida_dir=Path(args.salida) if args.salida else None,
        crear_zip=not args.sin_zip,
    )
    print(f"OK | grupo={res['grupo']} | dia={res['fecha']} | mensajes={res['mensajes_exportados']} | media={res['media_empaquetada']}")
    print(f"TXT: {res['txt_path']}")
    if res["zip_path"]:
        print(f"ZIP: {res['zip_path']}")
        print(
            f'CMD llenar_caixa: python RONALD\\_analisis\\llenar_caixa.py "{res["grupo"]} - NC VARGAS.txt" '
            f'{res["fecha"]} --chatpix "{res["zip_path"]}"'
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())

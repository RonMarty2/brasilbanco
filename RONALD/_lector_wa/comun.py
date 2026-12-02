# -*- coding: utf-8 -*-
"""Utilidades compartidas del lector incremental de WhatsApp Web (SOLO LEER).

Zona exclusiva: RONALD/_lector_wa/
Datos locales (fuera de SynologyDrive): C:\\Users\\lmigu\\brasil_fotos_local\\wa_vivo\\
Perfil persistente propio: C:\\Users\\lmigu\\brasil_fotos_local\\wa_perfil\\
"""

from __future__ import annotations

import datetime
import hashlib
import json
import logging
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

DEFAULT_DATOS_DIR = Path(r"C:\Users\lmigu\brasil_fotos_local\wa_vivo")
DEFAULT_PERFIL_DIR = Path(r"C:\Users\lmigu\brasil_fotos_local\wa_perfil")

DIAS_SEMANA = {
    "lunes": 0, "monday": 0, "segunda": 0, "segunda-feira": 0,
    "martes": 1, "tuesday": 1, "terca": 1, "terca-feira": 1,
    "miercoles": 2, "wednesday": 2, "quarta": 2, "quarta-feira": 2,
    "jueves": 3, "thursday": 3, "quinta": 3, "quinta-feira": 3,
    "viernes": 4, "friday": 4, "sexta": 4, "sexta-feira": 4,
    "sabado": 5, "saturday": 5,
    "domingo": 6, "sunday": 6,
}

MESES_TEXTO = {
    "ene": 1, "enero": 1, "jan": 1, "january": 1, "janeiro": 1,
    "feb": 2, "febrero": 2, "february": 2, "fev": 2, "fevereiro": 2,
    "mar": 3, "marzo": 3, "march": 3, "marco": 3,
    "abr": 4, "abril": 4, "apr": 4, "april": 4,
    "may": 5, "mayo": 5, "mai": 5, "maio": 5,
    "jun": 6, "junio": 6, "june": 6, "junho": 6,
    "jul": 7, "julio": 7, "july": 7, "julho": 7,
    "ago": 8, "agosto": 8, "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "septiembre": 9, "september": 9, "set": 9, "setembro": 9,
    "oct": 10, "octubre": 10, "october": 10, "out": 10, "outubro": 10,
    "nov": 11, "noviembre": 11, "november": 11, "novembro": 11,
    "dic": 12, "diciembre": 12, "dec": 12, "december": 12, "dez": 12, "dezembro": 12,
}


def quitar_tildes(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def normalizar_grupo(titulo: str) -> str:
    """Convierte el título de un grupo de WhatsApp en nombre seguro de carpeta.

    Ejemplos:
        '📍LIDIANE - NC VARGAS' -> 'LIDIANE'
        '🪶FERNANDA MARIA - NC VARGAS' -> 'FERNANDA_MARIA'
        'JOSÉ ALBERTO - NC VARGAS' -> 'JOSE_ALBERTO'
        'JAPA 💴- NC VARGAS' -> 'JAPA'
    """
    s = (titulo or "").strip()
    s = re.sub(r"\s*-\s*NC\s*VARGAS\.?\s*$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*NC\s*VARGAS\.?\s*$", "", s, flags=re.IGNORECASE)
    s = quitar_tildes(s).upper()
    s = re.sub(r"[^A-Z0-9]+", "_", s).strip("_")
    return s or "GRUPO_SIN_NOMBRE"


def id_corto(msg_id: str, largo: int = 12) -> str:
    """Genera un identificador corto y seguro para nombres de archivo en Windows."""
    limpio = re.sub(r"[^A-Za-z0-9]", "", msg_id or "")
    if len(limpio) >= largo:
        # En data-id de WA Web la parte final es el ID único del mensaje
        sufijo = limpio[-largo:]
        return sufijo
    h = hashlib.sha1((msg_id or "sin_id").encode("utf-8")).hexdigest()[:largo]
    return f"{limpio}_{h}"[:largo] if limpio else h


def hora_segura_archivo(hora_hhmm: str) -> str:
    """Convierte '14:38' en '1438' (sin ':' inválido en Windows)."""
    m = re.search(r"(\d{1,2}):(\d{2})", hora_hhmm or "")
    if not m:
        return "0000"
    return f"{int(m.group(1)):02d}{int(m.group(2)):02d}"


def normalizar_hora_24(texto: str) -> str:
    """Convierte '11:47', '2:38 p. m.', '11:47 AM' -> 'HH:MM' en formato 24h."""
    s = (texto or "").strip().lower().replace("\u202f", " ").replace("\xa0", " ")
    m = re.search(r"(\d{1,2}):(\d{2})\s*(a\.?\s*m\.?|p\.?\s*m\.?)?", s)
    if not m:
        return "00:00"
    hh, mm, ampm = int(m.group(1)), int(m.group(2)), (m.group(3) or "").replace(".", "").replace(" ", "")
    if ampm == "pm" and hh < 12:
        hh += 12
    elif ampm == "am" and hh == 12:
        hh = 0
    return f"{hh:02d}:{mm:02d}"


def parsear_fecha_flexible(texto: str, referencia: datetime.date | None = None) -> datetime.date | None:
    """Parsea fechas de divisores o pre-plain-text de WhatsApp Web (ES/EN/PT)."""
    ref = referencia or datetime.date.today()
    s = quitar_tildes((texto or "").strip()).lower()
    if not s:
        return None
    if s in ("hoy", "today", "hoje"):
        return ref
    if s in ("ayer", "yesterday", "ontem"):
        return ref - datetime.timedelta(days=1)
    if s in DIAS_SEMANA:
        objetivo = DIAS_SEMANA[s]
        delta = (ref.weekday() - objetivo) % 7
        if delta == 0:
            delta = 7
        return ref - datetime.timedelta(days=delta)

    # dd/mm/yyyy o d/m/yyyy
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b", s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        # Por defecto d/m/y (estándar Bolivia/Brasil/ES); si b > 12 invertir
        day, month = (b, a) if b > 12 and a <= 12 else (a, b)
        try:
            return datetime.date(y, month, day)
        except ValueError:
            return None

    # '1 de diciembre de 2026' / '1 dez 2026'
    m = re.search(r"\b(\d{1,2})\s+(?:de\s+)?([a-z]+)(?:\s+de)?\s+(\d{4})\b", s)
    if m and m.group(2) in MESES_TEXTO:
        try:
            return datetime.date(int(m.group(3)), MESES_TEXTO[m.group(2)], int(m.group(1)))
        except ValueError:
            return None

    return None


def parsear_pre_plain_text(pre: str, referencia: datetime.date | None = None) -> tuple[str | None, str | None, str | None]:
    """Parsea el atributo data-pre-plain-text de WhatsApp Web.

    Ejemplos:
        '[11:47, 1/12/2026] +591 73648129: '
        '[2:38 p. m., 1/12/2026] PAGAMENTOS 🚀: '
        '[1/12/2026 11:47] Helio: '
    Devuelve: (fecha 'dd/mm/yyyy', hora 'HH:MM', autor)
    """
    if not pre:
        return None, None, None
    m = re.match(r"^\s*\[([^\]]+)\]\s*(.*?):\s*$", pre.strip())
    if not m:
        return None, None, None
    cab, autor = m.group(1).strip(), m.group(2).strip()
    hora = normalizar_hora_24(cab) if re.search(r"\d{1,2}:\d{2}", cab) else None
    fecha_dt = parsear_fecha_flexible(cab, referencia=referencia)
    fecha = fecha_dt.strftime("%d/%m/%Y") if fecha_dt else None
    return fecha, hora, (autor or None)


def formatear_fecha_export(fecha_str: str) -> str:
    """Convierte '01/12/2026' o '1/12/2026' -> '1/12/2026' (sin ceros a la izquierda, formato exportar móvil)."""
    dt = parsear_fecha_flexible(fecha_str)
    if not dt:
        return fecha_str
    return f"{dt.day}/{dt.month}/{dt.year}"


def clave_dd_mm(fecha_str: str) -> str:
    """Convierte '01/12/2026' o '1/12/2026' -> '01-12'."""
    dt = parsear_fecha_flexible(fecha_str)
    if not dt:
        return datetime.date.today().strftime("%d-%m")
    return dt.strftime("%d-%m")


def es_excel_operadora(nombre_archivo: str | None) -> bool:
    """True si el adjunto es un Excel de cierre entregado por una operadora (.xlsx / .xls)."""
    if not nombre_archivo:
        return False
    return Path(nombre_archivo).suffix.lower() in (".xlsx", ".xls")


def fecha_desde_excel_operadora(nombre_archivo: str | None) -> datetime.date | None:
    """Extrae la fecha de cierre desde el nombre del Excel de operadora.

    Soporta:
      - 'LIDIANE 01.12.2026.xlsx' (dd.mm.aaaa)
      - 'FERNANDA MARIA  011226.xlsx' / 'LIDIANE 301126.xlsx' (ddmmyy)
    """
    if not nombre_archivo:
        return None
    base = Path(nombre_archivo).stem
    m1 = re.search(r"\b(\d{2})\.(\d{2})\.(20\d{2})\b", base)
    if m1:
        try:
            return datetime.date(int(m1.group(3)), int(m1.group(2)), int(m1.group(1)))
        except ValueError:
            pass
    m2 = re.search(r"\b(\d{2})(\d{2})(\d{2})\b", base)
    if m2:
        try:
            return datetime.date(2000 + int(m2.group(3)), int(m2.group(2)), int(m2.group(1)))
        except ValueError:
            pass
    return None


def sanitizar_nombre_archivo(nombre: str, respaldo: str = "archivo.xlsx") -> str:
    limpio = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", (nombre or "").strip()).strip(". ")
    return limpio or respaldo


def es_mensaje_saldo_operadora(autor: str, texto: str) -> bool:
    """True si el mensaje trae un saldo de cierre escrito por operadora/cliente (no PAGAMENTOS)."""
    if not texto or (autor or "").startswith("PAGAMENTOS"):
        return False
    return bool(re.search(r"(?i)(?:saldo|de[bv]emos)\s*[\d.,]+|[\d.,]+\s*de[bv]emos", texto))


def cargar_estado(datos_dir: Path) -> dict[str, Any]:
    ruta = datos_dir / "estado.json"
    if not ruta.exists():
        return {"actualizado": None, "grupos": {}}
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except Exception:
        return {"actualizado": None, "grupos": {}}


def guardar_estado(datos_dir: Path, estado: dict[str, Any]) -> None:
    datos_dir.mkdir(parents=True, exist_ok=True)
    estado["actualizado"] = datetime.datetime.now().isoformat(timespec="seconds")
    ruta = datos_dir / "estado.json"
    tmp = datos_dir / "estado.json.tmp"
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, ruta)


def cargar_ids_jsonl(jsonl_path: Path) -> set[str]:
    ids: set[str] = set()
    if not jsonl_path.exists():
        return ids
    with jsonl_path.open("r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            try:
                obj = json.loads(linea)
                if obj.get("id"):
                    ids.add(str(obj["id"]))
            except Exception:
                continue
    return ids


def agregar_mensajes_jsonl(jsonl_path: Path, registros: list[dict[str, Any]]) -> int:
    """Agrega registros nuevos (deduplicados por 'id') a mensajes.jsonl."""
    if not registros:
        return 0
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    existentes = cargar_ids_jsonl(jsonl_path)
    nuevos = [r for r in registros if r.get("id") and str(r["id"]) not in existentes]
    if not nuevos:
        return 0
    with jsonl_path.open("a", encoding="utf-8") as f:
        for reg in nuevos:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
            existentes.add(str(reg["id"]))
    return len(nuevos)


def configurar_logger(datos_dir: Path, nombre: str = "lector_wa") -> logging.Logger:
    datos_dir.mkdir(parents=True, exist_ok=True)
    log_path = datos_dir / "lector.log"
    logger = logging.getLogger(nombre)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    return logger

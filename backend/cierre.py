"""
Motor de cierre de caja nocturno (CAIXA) para NC Vargas.

Reutiliza RONALD/_analisis/llenar_caixa.py en un proceso aparte (subprocess.run),
sin modificarlo ni escribir dentro de RONALD/_analisis/.
Guarda Excel y JSON por grupo (formato del tablero del jefe) en SAAS/salidas/<aaaa-mm-dd>/cierre/.
Solo lee chats exportados; nunca envia mensajes ni entra a bancos.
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
import unicodedata
import zipfile
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import openpyxl

RX_MSG = re.compile(r"^(\d{1,2}/\d{1,2}/\d{4}), (\d{1,2}:\d{2}) - ([^:]+): (.*)$")
RX_ADJUNTO_MEDIA = re.compile(r"^(.+?\.(?:jpg|jpeg|png|pdf)) \(archivo adjunto\)", re.I)
RX_ADJUNTO_XLSX = re.compile(r"^(.+?\.xlsx?) \(archivo adjunto\)", re.I)

COLS_ESTANDAR = [
    ("A", "B", "D"),
    ("G", "H", "J"),
    ("M", "N", "P"),
    ("S", "T", "V"),
    ("Y", "Z", "AB"),
    ("AE", "AF", "AH"),
    ("AK", "AL", "AN"),
]

EXTS_MULTIMEDIA = {".jpg", ".jpeg", ".png", ".pdf"}
TIMEOUT_MOTOR_SEGUNDOS = 300

# Patrones de cierre nocturno del grupo en el chat
RX_SALDO_CIERRE_1 = re.compile(
    r"(?i)(?<!do\s)(?<!del\s)\bsaldo\s*[:=]?\s*(-?\d[\d.,]*)(?!\s*(?:mil|dos|do|de)\b)"
)
RX_SALDO_CIERRE_2 = re.compile(r"(?i)\b(?:debemos|devemos)\s*[:=]?\s*(-?\d[\d.,]*)")
RX_SALDO_CIERRE_3 = re.compile(r"(?i)(-?\d[\d.,]*)\s*(?:debemos|devemos)\b")

RX_RESUMEN_MOTOR = re.compile(
    r"^precio cliente\s+(?P<p_cli>[^|]+)\|\s*SD ONTEM\s+(?P<sd_ontem>[^|]+)\|\s*"
    r"total calculado\s+(?P<calc_total>[^|]+)\|\s*"
    r"saldo que el cliente escribió esa noche\s+(?P<sd_hoy>.+)$"
)
RX_BLOQUE_PEDIDOS = re.compile(r"^bloque\s+(\S+)\s*(.*?)\s+(\d+)\s+pedidos$")


def obtener_raiz() -> Path:
    """Devuelve la raiz del proyecto (BRASILBANCO_RAIZ o carpeta padre de backend)."""
    env_raiz = os.environ.get("BRASILBANCO_RAIZ", "").strip()
    if env_raiz:
        return Path(env_raiz).resolve()
    return Path(__file__).resolve().parent.parent


def obtener_ruta_motor(raiz: Optional[Path] = None) -> Path:
    """Devuelve la ruta al motor RONALD/_analisis/llenar_caixa.py."""
    base = Path(raiz).resolve() if raiz else obtener_raiz()
    return base / "RONALD" / "_analisis" / "llenar_caixa.py"


def carpeta_chats_por_defecto(raiz: Optional[Path] = None) -> Path:
    """Devuelve la carpeta por defecto de chats exportados (RONALD/_chats)."""
    base = Path(raiz).resolve() if raiz else obtener_raiz()
    return base / "RONALD" / "_chats"


def carpeta_salidas_base() -> Path:
    """Carpeta base donde se guardan salidas de cierre: SAAS/salidas/."""
    d = obtener_raiz() / "SAAS" / "salidas"
    d.mkdir(parents=True, exist_ok=True)
    return d


def carpeta_salidas_cierre(dia: Optional[str] = None) -> Path:
    """Devuelve la carpeta de salida SAAS/salidas/<aaaa-mm-dd>/cierre/."""
    base = carpeta_salidas_base()
    if dia:
        fecha_obj, _ = normalizar_dia(dia)
        sub = base / fecha_obj.strftime("%Y-%m-%d") / "cierre"
        sub.mkdir(parents=True, exist_ok=True)
        return sub
    return base


def normalizar_dia(dia: str) -> Tuple[datetime.date, str]:
    """Convierte dd/mm/aaaa, dd.mm.aaaa, aaaa-mm-dd o dd-mm-aaaa a (date, 'dd/mm/aaaa')."""
    s = (dia or "").strip()
    if not s:
        raise ValueError("Debes indicar un día válido (por ejemplo 21/10/2026).")
    for fmt in ("%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            dt = datetime.datetime.strptime(s, fmt).date()
            return dt, f"{dt.day:02d}/{dt.month:02d}/{dt.year:04d}"
        except ValueError:
            continue
    raise ValueError(f"Formato de día no reconocido: '{dia}'. Usa dd/mm/aaaa.")


def _norm_ascii(texto: str) -> str:
    s = unicodedata.normalize("NFKD", str(texto or ""))
    s = s.encode("ascii", "ignore").decode("ascii")
    return " ".join(s.upper().split())


def _clave_cliente(nombre: str) -> str:
    limpio = re.sub(r"[^A-Z0-9]+", " ", _norm_ascii(nombre))
    return " ".join(limpio.split())


def _nombre_cliente_de_archivo(nombre: str) -> str:
    stem = Path(nombre).stem
    stem = re.sub(r"(?i)^chat\s+de\s+whatsapp\s+con\s+", "", stem).strip()
    stem = re.sub(r"^[^\w]+", "", stem, flags=re.UNICODE).strip()
    if " - " in stem:
        stem = stem.split(" - ", 1)[0].strip()
    elif "-" in stem and "NC VARGAS" in stem.upper():
        stem = re.split(r"\s*-\s*NC\s+VARGAS", stem, flags=re.I)[0].strip()
    return stem.strip() or Path(nombre).stem


def _parse_num(s: str) -> Optional[float]:
    t = (s or "").strip().rstrip(".,")
    if not t or t.lower() == "none":
        return None
    try:
        if "," in t or t.count(".") > 1:
            return float(t.replace(".", "").replace(",", "."))
        return float(t)
    except ValueError:
        return None


def _parse_num_bs(s: str) -> Optional[float]:
    t = (s or "").strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        try:
            return float(t.replace(".", ""))
        except ValueError:
            return None
    return _parse_num(t)


def _es_pedido_texto(linea: str) -> bool:
    s = (linea or "").replace("<Se editó este mensaje.>", "").strip()
    if not s:
        return False
    if re.match(r"^([\d.,]+)\s*x\s*([\d,.]+)\s*=\s*([\d.,]+)$", s, re.I):
        return True
    if re.match(r"(?i)^preciso de\s*([\d.,]+)", s):
        return True
    if re.match(r"(?i)^\d[\d.,]*\s*(bs)?$", s):
        return True
    if re.search(r"(?i)\b\d+(?:[.,]\d+)?\s*mil\b.*(?:saldo|qr|nesse|aqui)", s):
        return True
    if re.search(r"(?i)(?:corresponde|coloca).*\d+(?:[.,]\d+)?.*qr", s):
        return True
    return False


def _extraer_monto_texto(linea: str) -> Optional[float]:
    s = (linea or "").replace("<Se editó este mensaje.>", "").strip()
    eq = re.match(r"^([\d.,]+)\s*x\s*([\d,.]+)\s*=\s*([\d.,]+)$", s, re.I)
    if eq:
        return _parse_num_bs(eq.group(3))
    pre = re.match(r"(?i)^preciso de\s*([\d.,]+)", s)
    if pre:
        return _parse_num_bs(pre.group(1))
    if re.match(r"(?i)^\d[\d.,]*\s*(bs)?$", s):
        return _parse_num_bs(re.sub(r"(?i)\s*bs$", "", s))
    mil = re.search(r"(?i)\b(\d+(?:[.,]\d+)?)\s*mil\b", s)
    if mil:
        v = _parse_num(mil.group(1))
        return round(v * 1000.0, 2) if v is not None else None
    m = re.search(r"(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})|\d+(?:[.,]\d{1,2})?)", s)
    if m:
        return _parse_num_bs(m.group(1))
    return None


def _es_zip_con_multimedia(ruta_zip: Path) -> bool:
    try:
        with zipfile.ZipFile(ruta_zip) as zf:
            nombres = zf.namelist()
            tiene_txt = any(n.lower().endswith(".txt") for n in nombres)
            tiene_media = any(
                Path(n).suffix.lower() in EXTS_MULTIMEDIA
                for n in nombres
                if not n.endswith("/")
            )
            return tiene_txt and tiene_media
    except (zipfile.BadZipFile, OSError):
        return False


def _zip_tiene_txt(ruta_zip: Path) -> bool:
    try:
        with zipfile.ZipFile(ruta_zip) as zf:
            return any(n.lower().endswith(".txt") for n in zf.namelist())
    except (zipfile.BadZipFile, OSError):
        return False


def _leer_texto_de_zip(ruta_zip: Path) -> str:
    with zipfile.ZipFile(ruta_zip) as zf:
        txts = [n for n in zf.namelist() if n.lower().endswith(".txt")]
        if not txts:
            raise ValueError(f"El archivo zip '{ruta_zip.name}' no contiene ningún chat .txt.")
        mejor = max(txts, key=lambda n: zf.getinfo(n).file_size)
        return zf.read(mejor).decode("utf-8", errors="replace")


def _leer_texto_chat(
    ruta_txt: Optional[Path],
    ruta_zip: Optional[Path] = None,
) -> str:
    if ruta_zip and ruta_zip.is_file() and _zip_tiene_txt(ruta_zip):
        return _leer_texto_de_zip(ruta_zip)
    if ruta_txt and ruta_txt.is_file():
        if ruta_txt.suffix.lower() == ".zip":
            return _leer_texto_de_zip(ruta_txt)
        return ruta_txt.read_text(encoding="utf-8", errors="replace")
    raise FileNotFoundError("No se encontró el archivo de chat para este grupo.")


def _parsear_mensajes(texto: str) -> List[Tuple[datetime.date, str, str, str, str]]:
    """Parsea un chat exportado de WhatsApp a (fecha_date, fecha_str, hora_hhmm, autor, texto)."""
    msgs: List[List[Any]] = []
    cache_fechas: Dict[str, Optional[datetime.date]] = {}
    for linea in texto.replace("\u200e", "").splitlines():
        m = RX_MSG.match(linea)
        if m:
            f_str, hora, autor, cuerpo = m.groups()
            if f_str not in cache_fechas:
                try:
                    p_d, p_m, p_y = f_str.split("/")
                    cache_fechas[f_str] = datetime.date(int(p_y), int(p_m), int(p_d))
                except ValueError:
                    cache_fechas[f_str] = None
            f_date = cache_fechas[f_str]
            if f_date is not None:
                msgs.append([f_date, f_str, hora.zfill(5), autor.strip(), cuerpo])
        elif msgs:
            msgs[-1][4] += "\n" + linea
    return [(x[0], x[1], x[2], x[3], x[4]) for x in msgs]


def _extraer_saldo_mensaje(texto: str) -> Optional[float]:
    t = (texto or "").replace("<Se editó este mensaje.>", "").strip()
    if not t:
        return None
    for rx in (RX_SALDO_CIERRE_1, RX_SALDO_CIERRE_2, RX_SALDO_CIERRE_3):
        m = rx.search(t)
        if m:
            val = _parse_num_bs(m.group(1))
            if val is not None:
                return round(val, 2)
    return None


def _minutos_hora(hora: str) -> int:
    try:
        hh, mm = hora.split(":", 1)
        return int(hh) * 60 + int(mm)
    except ValueError:
        return 0


def _descubrir_chats(
    carpeta_chats: Path,
    raiz: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """
    Descubre grupos en carpeta_chats (.txt y .zip).
    Si carpeta_chats es RONALD/_chats, realiza una busqueda general de .zip del grupo en RONALD/.
    """
    carpeta = Path(carpeta_chats).resolve()
    if not carpeta.is_dir():
        return []

    raiz_res = Path(raiz).resolve() if raiz else obtener_raiz()
    grupos: Dict[str, Dict[str, Any]] = {}

    def _asegurar(nombre_cliente: str) -> Dict[str, Any]:
        clave = _clave_cliente(nombre_cliente)
        if clave not in grupos:
            grupos[clave] = {
                "cliente": nombre_cliente,
                "clave": clave,
                "ruta_txt": None,
                "ruta_zip_multimedia": None,
                "ruta_zip_texto": None,
                "archivo_chat": "",
            }
        return grupos[clave]

    # 1. Archivos .txt directos en carpeta_chats
    for entrada in sorted(carpeta.iterdir(), key=lambda p: p.name.lower()):
        if not entrada.is_file():
            continue
        low = entrada.name.lower()
        if low.endswith(".txt") and not low.startswith("_") and "detalle" not in low:
            cliente = _nombre_cliente_de_archivo(entrada.name)
            info = _asegurar(cliente)
            info["ruta_txt"] = entrada
            info["archivo_chat"] = entrada.name

    # 2. Archivos .zip en carpeta_chats y subcarpetas directas (ej. _zip)
    candidatos_zip: List[Path] = []
    vistos_zip = set()

    def _agregar_zips_dir(dir_path: Path) -> None:
        if not dir_path.is_dir():
            return
        for p in sorted(dir_path.iterdir(), key=lambda x: x.name.lower()):
            if p.is_file() and p.suffix.lower() == ".zip":
                res = p.resolve()
                if res not in vistos_zip:
                    vistos_zip.add(res)
                    candidatos_zip.append(p)

    _agregar_zips_dir(carpeta)
    for sub in sorted(carpeta.iterdir(), key=lambda x: x.name.lower()):
        if sub.is_dir():
            _agregar_zips_dir(sub)

    # 3. Busqueda general de .zip en RONALD/ (nivel raiz y subcarpetas directas)
    chats_defecto = (raiz_res / "RONALD" / "_chats").resolve()
    if carpeta == chats_defecto:
        ron_dir = raiz_res / "RONALD"
        _agregar_zips_dir(ron_dir)
        for sub in sorted(ron_dir.iterdir(), key=lambda x: x.name.lower()):
            if sub.is_dir():
                _agregar_zips_dir(sub)

    for zp in candidatos_zip:
        if not _zip_tiene_txt(zp):
            continue
        cliente = _nombre_cliente_de_archivo(zp.name)
        info = _asegurar(cliente)
        if _es_zip_con_multimedia(zp):
            prev = info["ruta_zip_multimedia"]
            if prev is None or zp.stat().st_size > prev.stat().st_size:
                info["ruta_zip_multimedia"] = zp
        else:
            if info["ruta_zip_texto"] is None:
                info["ruta_zip_texto"] = zp
        if not info["archivo_chat"]:
            info["archivo_chat"] = zp.name

    return sorted(grupos.values(), key=lambda g: g["clave"])


def _analizar_movimiento_dia(
    msgs: List[Tuple[datetime.date, str, str, str, str]],
    fecha_obj: datetime.date,
) -> Dict[str, Any]:
    """
    Determina si un grupo tuvo movimiento real en fecha_obj (pedido, Pix o pago QR).
    Saludos solos, cambios de taxa solos y cierres de madrugada del dia anterior no cuentan.
    """
    msgs_dia = [m for m in msgs if m[0] == fecha_obj]
    if not msgs_dia:
        return {
            "tiene_movimiento": False,
            "mensajes_dia": 0,
            "pedidos_texto": 0,
            "adjuntos_cliente": 0,
            "pagos_qr": 0,
            "cerrado_en_chat": False,
        }

    horas_cierre_madrugada: List[int] = []
    hora_bom_dia: Optional[int] = None
    for _, _, hora, autor, cuerpo in msgs_dia:
        primera = (cuerpo.splitlines() or [""])[0].strip()
        min_h = _minutos_hora(hora)
        if autor.startswith("PAGAMENTOS"):
            if "bom dia" in primera.lower() and hora_bom_dia is None:
                hora_bom_dia = min_h
            continue
        if min_h < 360 and (_extraer_saldo_mensaje(cuerpo) is not None or primera in ("✅", "✅✅")):
            horas_cierre_madrugada.append(min_h)

    horas_cierre_noche: List[int] = []
    vio_encerrando = False
    for _, _, hora, autor, cuerpo in msgs_dia:
        primera = (cuerpo.splitlines() or [""])[0].strip()
        if autor.startswith("PAGAMENTOS") and "encerrando" in cuerpo.lower():
            vio_encerrando = True
        elif vio_encerrando and not autor.startswith("PAGAMENTOS"):
            if _extraer_saldo_mensaje(cuerpo) is not None or primera in ("✅", "✅✅"):
                horas_cierre_noche.append(_minutos_hora(hora))

    pedidos_texto = 0
    adjuntos_cliente = 0
    pagos_qr = 0
    cerrado = False

    for _, _, hora, autor, cuerpo in msgs_dia:
        lineas = cuerpo.splitlines() or [""]
        primera = lineas[0].replace("<Se editó este mensaje.>", "").strip()
        min_h = _minutos_hora(hora)

        if autor.startswith("PAGAMENTOS"):
            if "encerrando" in cuerpo.lower():
                cerrado = True
            if RX_ADJUNTO_XLSX.match(primera):
                continue
            if RX_ADJUNTO_MEDIA.match(primera) or "<Multimedia omitido>" in primera:
                pagos_qr += 1
            continue

        if not primera or primera in (".", "✅", "✅✅", "#"):
            continue
        if "Se eliminó este mensaje" in primera or "Esperando este mensaje" in primera:
            continue
        if RX_ADJUNTO_XLSX.match(primera):
            continue

        es_antes_bom_dia = hora_bom_dia is None or min_h < hora_bom_dia
        if min_h < 360 and es_antes_bom_dia and horas_cierre_madrugada:
            if any(abs(min_h - hc) <= 5 for hc in horas_cierre_madrugada):
                continue

        if cerrado and horas_cierre_noche and any(abs(min_h - hc) <= 2 for hc in horas_cierre_noche):
            if "<Multimedia omitido>" in primera or _extraer_saldo_mensaje(cuerpo) is not None:
                continue

        if RX_ADJUNTO_MEDIA.match(primera) or "<Multimedia omitido>" in primera:
            adjuntos_cliente += 1
            if len(lineas) > 1 and any(_es_pedido_texto(ln) for ln in lineas[1:]):
                pedidos_texto += 1
            continue

        if _es_pedido_texto(primera):
            pedidos_texto += 1

    return {
        "tiene_movimiento": (pedidos_texto > 0) or (adjuntos_cliente > 0) or (pagos_qr > 0),
        "mensajes_dia": len(msgs_dia),
        "pedidos_texto": pedidos_texto,
        "adjuntos_cliente": adjuntos_cliente,
        "pagos_qr": pagos_qr,
        "cerrado_en_chat": cerrado,
    }


def buscar_ultimo_saldo_chat(
    msgs: List[Tuple[datetime.date, str, str, str, str]],
    fecha_obj: datetime.date,
) -> Tuple[Optional[float], Optional[str]]:
    """
    Obtiene el saldo de ayer = ultimo cierre del grupo en el chat antes de la jornada.
    1) Revisa ventana directa ayer tras encerrando -> hoy < 09:00.
    2) Si no hubo cierre ayer (ej. domingo), busca el ultimo cierre hasta 15 dias atras.
    """
    ayer = fecha_obj - datetime.timedelta(days=1)

    saldo = None
    origen = None
    cerrado_ayer = False
    for f_date, f_str, hora, autor, cuerpo in msgs:
        if f_date == ayer and "encerrando" in cuerpo.lower():
            cerrado_ayer = True
        if (cerrado_ayer and f_date == ayer) or (f_date == fecha_obj and hora < "09:00"):
            if not autor.startswith("PAGAMENTOS"):
                val = _extraer_saldo_mensaje(cuerpo)
                if val is not None:
                    saldo = val
                    origen = f"{f_str} {hora}"
    if saldo is not None:
        return saldo, origen

    limite_min = fecha_obj - datetime.timedelta(days=15)
    cerrado_por_dia: Dict[datetime.date, bool] = {}
    ultimo: Tuple[Optional[float], Optional[str]] = (None, None)

    for f_date, f_str, hora, autor, cuerpo in msgs:
        if f_date < limite_min:
            continue
        if f_date > fecha_obj or (f_date == fecha_obj and hora >= "09:00"):
            break
        if autor.startswith("PAGAMENTOS") and "encerrando" in cuerpo.lower():
            cerrado_por_dia[f_date] = True
            continue
        if autor.startswith("PAGAMENTOS"):
            continue
        if cerrado_por_dia.get(f_date, False) or hora >= "19:00" or hora < "09:00":
            val = _extraer_saldo_mensaje(cuerpo)
            if val is not None:
                ultimo = (val, f"{f_str} {hora}")

    return ultimo


def listar_grupos_con_movimiento(
    dia: str,
    carpeta_chats: Optional[Union[str, Path]] = None,
    raiz: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Detecta grupos con movimiento real en el dia indicado (saludos solos no cuentan)."""
    fecha_obj, _ = normalizar_dia(dia)
    raiz_res = Path(raiz).resolve() if raiz else obtener_raiz()
    carpeta = Path(carpeta_chats).resolve() if carpeta_chats else carpeta_chats_por_defecto(raiz_res)

    descubiertos = _descubrir_chats(carpeta, raiz=raiz_res)
    resultado: List[Dict[str, Any]] = []

    for info in descubiertos:
        zip_usar = info["ruta_zip_multimedia"] or info["ruta_zip_texto"]
        try:
            texto = _leer_texto_chat(info["ruta_txt"], zip_usar)
        except Exception:
            continue
        msgs = _parsear_mensajes(texto)
        mov = _analizar_movimiento_dia(msgs, fecha_obj)
        if mov["tiene_movimiento"]:
            resultado.append(
                {
                    "cliente": info["cliente"],
                    "clave": info["clave"],
                    "archivo_chat": info["archivo_chat"],
                    "ruta_chat": str(info["ruta_txt"] or zip_usar),
                    "tiene_multimedia": info["ruta_zip_multimedia"] is not None,
                    "ruta_zip": str(info["ruta_zip_multimedia"]) if info["ruta_zip_multimedia"] else None,
                    "mensajes_dia": mov["mensajes_dia"],
                    "pedidos_texto": mov["pedidos_texto"],
                    "adjuntos_cliente": mov["adjuntos_cliente"],
                    "pagos_qr": mov["pagos_qr"],
                    "cerrado_en_chat": mov["cerrado_en_chat"],
                }
            )

    return resultado


def _parsear_stdout_motor(stdout: str) -> Dict[str, Any]:
    """Extrae avisos, totales calculados y notas de bloque desde stdout de llenar_caixa.py."""
    avisos: List[str] = []
    notas_por_bloque: List[Tuple[str, str, int]] = []
    p_cli: Optional[float] = None
    sd_ontem: Optional[float] = None
    calc_total: Optional[float] = None
    sd_hoy: Optional[float] = None

    for linea in (stdout or "").splitlines():
        s = linea.strip()
        if not s:
            continue
        if s.startswith("AVISO "):
            avisos.append(s[6:].strip())
            continue
        m_res = RX_RESUMEN_MOTOR.match(s)
        if m_res:
            p_cli = _parse_num(m_res.group("p_cli"))
            sd_ontem = _parse_num(m_res.group("sd_ontem"))
            calc_total = _parse_num(m_res.group("calc_total"))
            sd_hoy = _parse_num(m_res.group("sd_hoy"))
            continue
        m_blq = RX_BLOQUE_PEDIDOS.match(s)
        if m_blq:
            notas_por_bloque.append((m_blq.group(1), m_blq.group(2).strip(), int(m_blq.group(3))))

    return {
        "avisos": avisos,
        "notas_por_bloque": notas_por_bloque,
        "p_cli": p_cli,
        "sd_ontem": sd_ontem,
        "calc_total": calc_total,
        "sd_hoy": sd_hoy,
    }


def _leer_excel_generado(
    ruta_excel: Path,
    notas_por_bloque: List[Tuple[str, str, int]],
) -> Tuple[List[Dict[str, Any]], float, float, Optional[float]]:
    """Lee las columnas escritas por llenar_caixa.py en el Excel generado."""
    wb = openpyxl.load_workbook(str(ruta_excel), data_only=False)
    try:
        ws = wb.active

        def _es_num(v: Any) -> bool:
            return isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0

        # Mapa rapido de notas (por ejemplo "tras cierre") segun posicion de bloque
        notas_expandidas: List[str] = []
        for _, nota, n_ped in notas_por_bloque:
            trozos = max(1, (n_ped + 42) // 43)
            notas_expandidas.extend([nota] * trozos)

        bloques_res: List[Dict[str, Any]] = []
        total_enviamos_bs = 0.0
        total_enviou_brl = 0.0

        for idx, (ct, ce, cs) in enumerate(COLS_ESTANDAR):
            t_val = ws[ct + "1"].value
            pix_vals = [
                round(float(ws[f"{ce}{r}"].value), 2)
                for r in range(3, 46)
                if _es_num(ws[f"{ce}{r}"].value)
            ]
            ped_vals = [
                round(float(ws[f"{cs}{r}"].value), 2)
                for r in range(3, 46)
                if _es_num(ws[f"{cs}{r}"].value)
            ]
            if not pix_vals and not ped_vals and not _es_num(t_val):
                continue

            tv = round(float(t_val), 3) if _es_num(t_val) else 0.0
            bs_sum = round(sum(ped_vals), 2)
            eu_sum = round(sum(pix_vals), 2)
            saldo_blq = round(eu_sum * tv - bs_sum, 2)  # sin Pix el bloque queda en contra (-Bs), igual que la caja real

            total_enviamos_bs += bs_sum
            total_enviou_brl += eu_sum
            nota = notas_expandidas[idx] if idx < len(notas_expandidas) else ""

            bloques_res.append(
                {
                    "taxa": tv,
                    "nota": nota,
                    "pedidos": len(ped_vals),
                    "pix": len(pix_vals),
                    "total_enviamos_bs": bs_sum,
                    "total_enviou_brl": eu_sum,
                    "saldo_bloque": saldo_blq,
                }
            )

        f62_val = ws["F62"].value
        f62 = round(float(f62_val), 2) if isinstance(f62_val, (int, float)) and not isinstance(f62_val, bool) else None
        return bloques_res, round(total_enviamos_bs, 2), round(total_enviou_brl, 2), f62
    finally:
        wb.close()


def _ejecutar_motor_subprocess(
    motor_path: Path,
    dia_fmt: str,
    cliente_limpio: str,
    texto_chat: str,
    ruta_zip_multimedia: Optional[Path],
    sd_ontem: Optional[float],
    destino_excel: Path,
    dir_trabajo_base: Path,
) -> Tuple[bool, Dict[str, Any], str]:
    """
    Ejecuta llenar_caixa.py en un proceso aparte (subprocess.run con timeout=300)
    dentro de una carpeta temporal en SAAS/salidas/<aaaa-mm-dd>/cierre/.
    Nunca escribe en RONALD/_analisis/ ni modifica el script original.
    """
    if not motor_path.is_file():
        return False, {}, f"No se encontró el motor de CAIXA: {motor_path}"

    ron_origen = motor_path.parent.parent
    plantilla_origen = ron_origen / "CAIXA EM BRANCO 2.xlsx"
    if not plantilla_origen.is_file():
        return False, {}, f"No se encontró la plantilla vacía: {plantilla_origen}"

    fecha_obj, _ = normalizar_dia(dia_fmt)
    dir_trabajo_base.mkdir(parents=True, exist_ok=True)
    destino_excel.parent.mkdir(parents=True, exist_ok=True)

    nombre_chat_seguro = re.sub(r"[^\w\- ]+", "_", cliente_limpio).strip() or "CLIENTE"
    chat_arg = f"{nombre_chat_seguro} - chat.txt"

    with tempfile.TemporaryDirectory(prefix="_proc_", dir=str(dir_trabajo_base)) as tmp_dir:
        tmp_path = Path(tmp_dir)
        tmp_ron = tmp_path / "RONALD"
        tmp_analisis = tmp_ron / "_analisis"
        tmp_chats = tmp_ron / "_chats"
        tmp_analisis.mkdir(parents=True, exist_ok=True)
        tmp_chats.mkdir(parents=True, exist_ok=True)

        # Copiar solo los archivos de lectura necesarios al entorno aislado del subproceso
        shutil.copy2(str(plantilla_origen), str(tmp_ron / "CAIXA EM BRANCO 2.xlsx"))
        tmp_motor = tmp_analisis / "llenar_caixa.py"
        shutil.copy2(str(motor_path), str(tmp_motor))

        if ruta_zip_multimedia is None:
            (tmp_chats / chat_arg).write_text(texto_chat, encoding="utf-8")

        cmd = [sys.executable, str(tmp_motor), chat_arg, dia_fmt]
        if ruta_zip_multimedia is not None:
            cmd.extend(["--chatpix", str(ruta_zip_multimedia)])
        if sd_ontem is not None:
            cmd.extend(["--sd-ontem", f"{sd_ontem:.2f}".replace(".", ",")])

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=TIMEOUT_MOTOR_SEGUNDOS,
                env=env,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return False, {}, f"El proceso tardó más de {TIMEOUT_MOTOR_SEGUNDOS} segundos."
        except Exception as err:
            return False, {}, f"No se pudo lanzar el proceso: {err}"

        if proc.returncode != 0:
            detalle_err = (proc.stderr or proc.stdout or "").strip().splitlines()
            ultimo = detalle_err[-1] if detalle_err else f"código {proc.returncode}"
            return False, {}, f"Error al armar la hoja ({ultimo})"

        cliente_motor = chat_arg.split(" - ")[0].split(".")[0].strip()
        excel_tmp = tmp_analisis / f"CAIXA_{cliente_motor}_{fecha_obj.strftime('%d.%m.%Y')}_CIEGAS.xlsx"
        if not excel_tmp.is_file():
            candidatos = list(tmp_analisis.glob("CAIXA_*_CIEGAS.xlsx"))
            excel_tmp = candidatos[0] if candidatos else excel_tmp

        if not excel_tmp.is_file():
            return False, {}, "El proceso terminó sin generar el archivo Excel."

        if destino_excel.exists():
            destino_excel.unlink()
        shutil.move(str(excel_tmp), str(destino_excel))

        info_stdout = _parsear_stdout_motor(proc.stdout)
        return True, info_stdout, ""


def _construir_por_confirmar(
    avisos_motor: List[str],
    msgs: List[Tuple[datetime.date, str, str, str, str]],
    fecha_obj: datetime.date,
    con_multimedia: bool,
) -> Tuple[List[Dict[str, Any]], List[str], int]:
    """
    Construye la lista POR CONFIRMAR (monto, hora, motivo, archivo_foto),
    avisos informativos y el conteo de comprobantes repetidos.
    """
    msgs_hoy = [m for m in msgs if m[0] == fecha_obj]

    hora_por_archivo: Dict[str, str] = {}
    primera_hora_pedido = ""
    omitidas_cliente = 0
    primera_hora_omitida = ""

    horas_cierre_madrugada: List[int] = []
    hora_bom_dia: Optional[int] = None
    for _, _, hora, autor, cuerpo in msgs_hoy:
        primera = (cuerpo.splitlines() or [""])[0].strip()
        min_h = _minutos_hora(hora)
        if autor.startswith("PAGAMENTOS"):
            if "bom dia" in primera.lower() and hora_bom_dia is None:
                hora_bom_dia = min_h
        elif min_h < 360 and (_extraer_saldo_mensaje(cuerpo) is not None or primera in ("✅", "✅✅")):
            horas_cierre_madrugada.append(min_h)

    horas_cierre_noche: List[int] = []
    vio_encerrando = False
    for _, _, hora, autor, cuerpo in msgs_hoy:
        primera = (cuerpo.splitlines() or [""])[0].strip()
        if autor.startswith("PAGAMENTOS") and "encerrando" in cuerpo.lower():
            vio_encerrando = True
        elif vio_encerrando and not autor.startswith("PAGAMENTOS"):
            if _extraer_saldo_mensaje(cuerpo) is not None or primera in ("✅", "✅✅"):
                horas_cierre_noche.append(_minutos_hora(hora))

    for _, _, hora, autor, cuerpo in msgs_hoy:
        primera = (cuerpo.splitlines() or [""])[0].replace("<Se editó este mensaje.>", "").strip()
        m_adj = RX_ADJUNTO_MEDIA.match(primera)
        if m_adj:
            hora_por_archivo[m_adj.group(1)] = hora
        if not autor.startswith("PAGAMENTOS"):
            min_h = _minutos_hora(hora)
            es_madrugada_cierre = (
                min_h < 360
                and (hora_bom_dia is None or min_h < hora_bom_dia)
                and any(abs(min_h - hc) <= 5 for hc in horas_cierre_madrugada)
            )
            es_noche_cierre = (
                vio_encerrando
                and any(abs(min_h - hc) <= 2 for hc in horas_cierre_noche)
            )
            if not primera_hora_pedido and _es_pedido_texto(primera):
                primera_hora_pedido = hora
            if "<Multimedia omitido>" in primera and not es_madrugada_cierre and not es_noche_cierre:
                omitidas_cliente += 1
                if not primera_hora_omitida:
                    primera_hora_omitida = hora

    por_confirmar: List[Dict[str, Any]] = []
    informativos: List[str] = []
    repetidos = 0

    for av in list(dict.fromkeys(avisos_motor or [])):
        if av.startswith("Pix repetido:"):
            repetidos += 1
            informativos.append(av)
            continue

        if (
            av.startswith("Taxa al arrancar leída del saludo")
            or av.startswith("Taxa al arrancar dada por el operador")
            or ": releído al doble," in av
            or (av.startswith("Bloque ") and ": precio " in av)
            or "de otra fecha" in av
        ):
            informativos.append(av)
            continue

        m_sm = re.match(r"^Pix sin monto legible:\s*(.+?)\s*\(bloque\s*(.+?)\)", av)
        if m_sm:
            fn, tx = m_sm.group(1).strip(), m_sm.group(2).strip()
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": hora_por_archivo.get(fn, ""),
                    "motivo": f"No se pudo leer el monto en la foto del Pix (precio {tx})",
                    "archivo_foto": fn,
                }
            )
            continue

        m_sz = re.match(r"^Pix sin archivo en el zip:\s*(.+?)\s*\(bloque\s*(.+?)\)", av)
        if m_sz:
            fn, tx = m_sz.group(1).strip(), m_sz.group(2).strip()
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": hora_por_archivo.get(fn, ""),
                    "motivo": f"El chat nombra este comprobante pero falta el archivo en el zip (precio {tx})",
                    "archivo_foto": fn,
                }
            )
            continue

        if av.startswith("Pix en bloque ") and "sin pedidos" in av:
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": "",
                    "motivo": "Llegaron comprobantes Pix en un precio que no tiene pedidos en bolivianos",
                    "archivo_foto": None,
                }
            )
            continue

        if "ENVIOU vacío" in av:
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": primera_hora_pedido,
                    "motivo": "Faltan las fotos de los Pix para sumar los reales enviados (ENVIOU vacío)",
                    "archivo_foto": None,
                }
            )
            continue

        if av.startswith("Taxa al arrancar"):
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": primera_hora_pedido,
                    "motivo": "No apareció el precio de la mañana en el saludo; confirma la primera tasa",
                    "archivo_foto": None,
                }
            )
            continue

        if "Saldo» de anoche" in av or "F62 vacío" in av:
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": "",
                    "motivo": "No se encontró el saldo de ayer en el chat; falta escribirlo a mano",
                    "archivo_foto": None,
                }
            )
            continue

        if av.startswith("Son ") and "solo caben 7" in av:
            por_confirmar.append(
                {
                    "monto": None,
                    "hora": "",
                    "motivo": "Hubo más de 7 bloques de precio en el día y la hoja solo tiene 7 columnas",
                    "archivo_foto": None,
                }
            )
            continue

        por_confirmar.append(
            {
                "monto": None,
                "hora": "",
                "motivo": av,
                "archivo_foto": None,
            }
        )

    if omitidas_cliente > 0:
        if con_multimedia:
            motivo_om = f"Faltan {omitidas_cliente} fotos o comprobantes del cliente que quedaron omitidos en el zip"
        else:
            motivo_om = f"Faltan {omitidas_cliente} fotos o comprobantes del cliente (chat exportado sin archivos)"
        por_confirmar.append(
            {
                "monto": None,
                "hora": primera_hora_omitida,
                "motivo": motivo_om,
                "archivo_foto": None,
            }
        )

    ultimo_monto_cli: Optional[float] = None
    ultima_foto_cli: Optional[str] = None
    horas_eliminado: List[str] = []

    for _, _, hora, autor, cuerpo in msgs_hoy:
        primera = (cuerpo.splitlines() or [""])[0].replace("<Se editó este mensaje.>", "").strip()
        low = cuerpo.lower()

        if not autor.startswith("PAGAMENTOS"):
            m_adj = RX_ADJUNTO_MEDIA.match(primera)
            if m_adj:
                ultima_foto_cli = m_adj.group(1)
            elif _es_pedido_texto(primera):
                ultimo_monto_cli = _extraer_monto_texto(primera)

        if "se eliminó este mensaje" in low or "esperando este mensaje" in low:
            if _minutos_hora(hora) >= 360:
                horas_eliminado.append(hora)
            continue

        if re.search(r"(?i)\bdoble\b", cuerpo):
            repetidos += 1
            por_confirmar.append(
                {
                    "monto": ultimo_monto_cli,
                    "hora": hora,
                    "motivo": "Se marcó un comprobante como «Doble» (repetido); verifica que no se haya sumado dos veces",
                    "archivo_foto": ultima_foto_cli,
                }
            )
        elif re.search(r"(?i)\b(?:no es nuestro|no es para gente|nao e nosso)\b", cuerpo):
            por_confirmar.append(
                {
                    "monto": ultimo_monto_cli,
                    "hora": hora,
                    "motivo": "Se avisó que un comprobante no corresponde a la empresa; verifica no sumarlo",
                    "archivo_foto": ultima_foto_cli,
                }
            )
        elif re.search(r"(?i)\bqr\s+vencido\b", cuerpo):
            por_confirmar.append(
                {
                    "monto": ultimo_monto_cli,
                    "hora": hora,
                    "motivo": "Hubo un «QR vencido»; revisa que el monto no quede anotado dos veces",
                    "archivo_foto": ultima_foto_cli,
                }
            )
        elif not autor.startswith("PAGAMENTOS") and re.search(r"(?i)\bdo\s+saldo\b", cuerpo):
            monto_ds = _extraer_monto_texto(cuerpo) or ultimo_monto_cli
            por_confirmar.append(
                {
                    "monto": monto_ds,
                    "hora": hora,
                    "motivo": "El cliente pidió pagar «do saldo» (con su saldo a favor, sin Pix nuevo)",
                    "archivo_foto": ultima_foto_cli,
                }
            )

    if horas_eliminado:
        if len(horas_eliminado) == 1:
            motivo_el = "Se eliminó un mensaje en el chat; revisa si era un pedido o comprobante"
        else:
            motivo_el = f"Se eliminaron {len(horas_eliminado)} mensajes en el chat ({', '.join(horas_eliminado[:4])}); revisa si faltó algún monto"
        por_confirmar.append(
            {
                "monto": None,
                "hora": horas_eliminado[0],
                "motivo": motivo_el,
                "archivo_foto": None,
            }
        )

    return por_confirmar, informativos, repetidos


def _leer_caixa_real(ruta_real: Path) -> Dict[str, Any]:
    """Lee una CAIXA hecha a mano (estandar HELIO o desplazada 1 columna como KARINA)."""
    wb_v = openpyxl.load_workbook(str(ruta_real), data_only=True)
    wb_f = openpyxl.load_workbook(str(ruta_real), data_only=False)
    try:
        ws_v = wb_v.active
        ws_f = wb_f.active

        def _es_num(v: Any) -> bool:
            return isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0

        def _texto_formula(v: Any) -> str:
            if v is None:
                return ""
            if hasattr(v, "text"):
                return str(getattr(v, "text") or "")
            return str(v)

        hdr_row = None
        cols_eu: List[int] = []
        for r in range(1, min(ws_v.max_row, 4) + 1):
            encontradas = [
                c
                for c in range(1, ws_v.max_column + 1)
                if isinstance(ws_v.cell(r, c).value, str)
                and "ENVIOU" in ws_v.cell(r, c).value.upper()
            ]
            if encontradas:
                hdr_row = r
                cols_eu = encontradas
                break

        bloques_raw: List[Dict[str, Any]] = []
        if hdr_row is not None and cols_eu:
            for col_eu in cols_eu:
                tasa = 0.0
                if hdr_row >= 2:
                    for tc in (col_eu - 1, col_eu, col_eu + 1):
                        if tc >= 1:
                            tv = ws_v.cell(hdr_row - 1, tc).value
                            if isinstance(tv, (int, float)) and not isinstance(tv, bool) and 0.5 <= float(tv) <= 10.0:
                                tasa = round(float(tv), 3)
                                break
                col_ea = next(
                    (
                        c
                        for c in range(col_eu + 1, min(col_eu + 5, ws_v.max_column + 1))
                        if isinstance(ws_v.cell(hdr_row, c).value, str)
                        and "ENVIAMOS" in ws_v.cell(hdr_row, c).value.upper()
                    ),
                    col_eu + 2,
                )
                fila_fin = 46
                for r in range(hdr_row + 1, min(ws_f.max_row, 90) + 1):
                    f1 = _texto_formula(ws_f.cell(r, col_eu).value).upper()
                    f2 = _texto_formula(ws_f.cell(r, col_ea).value).upper()
                    if "SUM(" in f1 or "SOMA(" in f1 or "SUM(" in f2 or "SOMA(" in f2:
                        fila_fin = r
                        break

                pix_vals = [
                    round(float(ws_v.cell(r, col_eu).value), 2)
                    for r in range(hdr_row + 1, fila_fin)
                    if _es_num(ws_v.cell(r, col_eu).value)
                ]
                ped_vals = [
                    round(float(ws_v.cell(r, col_ea).value), 2)
                    for r in range(hdr_row + 1, fila_fin)
                    if _es_num(ws_v.cell(r, col_ea).value)
                ]
                if pix_vals or ped_vals or tasa:
                    bloques_raw.append({"taxa": tasa, "pix": pix_vals, "pedidos": ped_vals})
        else:
            for ct, ce, cs in COLS_ESTANDAR:
                t_val = ws_v[ct + "1"].value
                tasa = round(float(t_val), 3) if _es_num(t_val) else 0.0
                fila_fin = 46
                for r in range(3, 90):
                    if re.match(r"=\s*(?:SUM|SOMA)\(", _texto_formula(ws_f[f"{cs}{r}"].value).upper()):
                        fila_fin = r
                        break
                pix_vals = [
                    round(float(ws_v[f"{ce}{r}"].value), 2)
                    for r in range(3, fila_fin)
                    if _es_num(ws_v[f"{ce}{r}"].value)
                ]
                ped_vals = [
                    round(float(ws_v[f"{cs}{r}"].value), 2)
                    for r in range(3, fila_fin)
                    if _es_num(ws_v[f"{cs}{r}"].value)
                ]
                if pix_vals or ped_vals:
                    bloques_raw.append({"taxa": tasa, "pix": pix_vals, "pedidos": ped_vals})

        desplazada = bool(cols_eu and cols_eu[0] >= 3)
        orden_62 = ("G62", "F62", "E62") if desplazada else ("F62", "G62", "E62")
        orden_65 = ("G65", "F65", "E65") if desplazada else ("F65", "G65", "E65")

        sd_ontem = 0.0
        for coord in orden_62:
            v = ws_v[coord].value
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                sd_ontem = round(float(v), 2)
                break

        saldo_final = None
        for coord in orden_65:
            v = ws_v[coord].value
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                saldo_final = round(float(v), 2)
                break

        saldo_bloques = sum(sum(b["pix"]) * b["taxa"] - sum(b["pedidos"]) for b in bloques_raw)
        if saldo_final is None:
            saldo_final = round(sd_ontem + saldo_bloques, 2)

        return {"bloques": bloques_raw, "saldo_ayer": sd_ontem, "saldo_final": saldo_final}
    finally:
        wb_v.close()
        wb_f.close()


def comparar_con_real(
    resultado_grupo: Dict[str, Any],
    ruta_real: Union[str, Path],
) -> Dict[str, Any]:
    """Compara el resultado del programa contra una CAIXA real (.xlsx) por bloque y total."""
    path_real = Path(ruta_real)
    if not path_real.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de CAIXA real: {path_real}")

    real = _leer_caixa_real(path_real)

    prog_por_taxa: Dict[float, Dict[str, Any]] = OrderedDict()
    for b in resultado_grupo.get("bloques") or []:
        t = round(float(b["taxa"]), 3)
        acc = prog_por_taxa.setdefault(t, {"enviou": 0.0, "enviamos": 0.0, "pix": 0, "pedidos": 0})
        acc["enviou"] += float(b.get("total_enviou_brl", 0.0))
        acc["enviamos"] += float(b.get("total_enviamos_bs", 0.0))
        acc["pix"] += int(b.get("pix", 0))
        acc["pedidos"] += int(b.get("pedidos", 0))

    real_por_taxa: Dict[float, Dict[str, Any]] = OrderedDict()
    for b in real["bloques"]:
        t = round(float(b["taxa"]), 3)
        if t == 0.0 and not b["pix"] and not b["pedidos"]:
            continue
        acc = real_por_taxa.setdefault(t, {"enviou": 0.0, "enviamos": 0.0, "pix": 0, "pedidos": 0})
        acc["enviou"] += sum(b["pix"])
        acc["enviamos"] += sum(b["pedidos"])
        acc["pix"] += len(b["pix"])
        acc["pedidos"] += len(b["pedidos"])

    todas_taxas = list(OrderedDict.fromkeys(list(prog_por_taxa.keys()) + list(real_por_taxa.keys())))
    por_bloque: List[Dict[str, Any]] = []

    for t in todas_taxas:
        p = prog_por_taxa.get(t, {"enviou": 0.0, "enviamos": 0.0, "pix": 0, "pedidos": 0})
        r = real_por_taxa.get(t, {"enviou": 0.0, "enviamos": 0.0, "pix": 0, "pedidos": 0})

        eu_p, eu_r = round(p["enviou"], 2), round(r["enviou"], 2)
        ea_p, ea_r = round(p["enviamos"], 2), round(r["enviamos"], 2)
        sb_p = round(eu_p * t - ea_p, 2)
        sb_r = round(eu_r * t - ea_r, 2)
        dif_sb = round(sb_p - sb_r, 2)
        dif_eu = round(eu_p - eu_r, 2)
        dif_ea = round(ea_p - ea_r, 2)

        por_bloque.append(
            {
                "taxa": t,
                "pedidos_prog": p["pedidos"],
                "pedidos_real": r["pedidos"],
                "pix_prog": p["pix"],
                "pix_real": r["pix"],
                "enviou_prog": eu_p,
                "enviou_real": eu_r,
                "dif_enviou": dif_eu,
                "enviamos_prog": ea_p,
                "enviamos_real": ea_r,
                "dif_enviamos": dif_ea,
                "saldo_bloque_prog": sb_p,
                "saldo_bloque_real": sb_r,
                "diferencia_saldo": dif_sb,
                "cuadra": abs(dif_sb) < 0.011 and abs(dif_eu) < 0.011 and abs(dif_ea) < 0.011,
            }
        )

    sf_prog = round(float(resultado_grupo.get("saldo_final", 0.0)), 2)
    sf_real = round(float(real["saldo_final"]), 2)
    dif_total = round(sf_prog - sf_real, 2)

    sa_prog = round(float(resultado_grupo.get("saldo_ayer") or 0.0), 2)
    sa_real = round(float(real["saldo_ayer"]), 2)

    ea_tot_prog = round(sum(b["enviamos_prog"] for b in por_bloque), 2)
    ea_tot_real = round(sum(b["enviamos_real"] for b in por_bloque), 2)
    eu_tot_prog = round(sum(b["enviou_prog"] for b in por_bloque), 2)
    eu_tot_real = round(sum(b["enviou_real"] for b in por_bloque), 2)

    cuadra_todo = abs(dif_total) < 0.011 and all(b["cuadra"] for b in por_bloque)

    return {
        "ruta_real": str(path_real),
        "archivo_real": path_real.name,
        "cuadra": cuadra_todo,
        "saldo_ayer_prog": sa_prog,
        "saldo_ayer_real": sa_real,
        "dif_saldo_ayer": round(sa_prog - sa_real, 2),
        "saldo_final_prog": sf_prog,
        "saldo_final_real": sf_real,
        "diferencia_total": dif_total,
        "enviamos_total_prog": ea_tot_prog,
        "enviamos_total_real": ea_tot_real,
        "dif_enviamos_total": round(ea_tot_prog - ea_tot_real, 2),
        "enviou_total_prog": eu_tot_prog,
        "enviou_total_real": eu_tot_real,
        "dif_enviou_total": round(eu_tot_prog - eu_tot_real, 2),
        "por_bloque": por_bloque,
    }


def _guardar_json_tablero(
    dir_out: Path,
    fecha_obj: datetime.date,
    resultado: Dict[str, Any],
    comprobantes_repetidos: int,
) -> Path:
    """
    Guarda el resumen del grupo como JSON en SAAS/salidas/<aaaa-mm-dd>/cierre/
    con el formato del tablero del jefe (backend/tablero.py).
    """
    nombre_limpio = re.sub(r"[^\w\-. ]+", "_", resultado["cliente"]).strip() or "CLIENTE"
    json_path = dir_out / f"{nombre_limpio}.json"
    comp = resultado.get("comparacion") or {}
    dudas = resultado.get("por_confirmar") or []
    sin_dudas = len(dudas) == 0
    movimientos = sum(int(b.get("pedidos", 0)) for b in (resultado.get("bloques") or []))

    payload = {
        "fecha": fecha_obj.strftime("%Y-%m-%d"),
        "grupo": resultado["cliente"],
        "tipo_planilla": "CAIXA",
        "estado": "LISTO" if sin_dudas else "POR_CONFIRMAR",
        "cerrado": sin_dudas,
        "moneda": "Bs",
        "saldo_final": resultado.get("saldo_final", 0.0),
        "total_reales": resultado.get("total_enviou_brl", 0.0),
        "total_bolivianos": resultado.get("total_enviamos_bs", 0.0),
        "movimientos": movimientos,
        "dudas": dudas,
        "comprobantes_repetidos": comprobantes_repetidos,
        "actualizado_en": datetime.datetime.now().isoformat(timespec="seconds"),
        "saldo_ayer": resultado.get("saldo_ayer"),
        "cuadra": comp.get("cuadra") if comp else None,
        "diferencia_total": comp.get("diferencia_total") if comp else None,
        "cliente": resultado["cliente"],
        "dia": resultado["dia"],
        "total_enviamos_bs": resultado.get("total_enviamos_bs", 0.0),
        "cantidad_dudas": len(dudas),
        "semaforo": resultado.get("semaforo", "amarillo"),
        "excel_nombre": resultado.get("excel_nombre"),
    }

    dir_out.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return json_path


def armar_caixa_grupo(
    dia: str,
    cliente_o_archivo: str,
    carpeta_chats: Optional[Union[str, Path]] = None,
    ruta_real: Optional[Union[str, Path]] = None,
    salida_dir: Optional[Union[str, Path]] = None,
    ruta_zip: Optional[Union[str, Path]] = None,
    raiz: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Arma la CAIXA de un grupo para el dia indicado llamando a RONALD/_analisis/llenar_caixa.py
    en un proceso aparte (subprocess.run). Si el proceso falla, devuelve el grupo con una duda
    sin tumbar el servidor y guarda el JSON para el tablero del jefe.
    """
    fecha_obj, dia_fmt = normalizar_dia(dia)
    raiz_res = Path(raiz).resolve() if raiz else obtener_raiz()
    carpeta = Path(carpeta_chats).resolve() if carpeta_chats else carpeta_chats_por_defecto(raiz_res)
    motor_path = obtener_ruta_motor(raiz_res)

    descubiertos = _descubrir_chats(carpeta, raiz=raiz_res)
    objetivo_clave = _clave_cliente(_nombre_cliente_de_archivo(cliente_o_archivo))
    objetivo_raw = _clave_cliente(cliente_o_archivo)

    elegido = None
    for info in descubiertos:
        if (
            info["clave"] == objetivo_clave
            or info["clave"] == objetivo_raw
            or info["archivo_chat"].lower() == cliente_o_archivo.lower()
        ):
            elegido = info
            break

    if elegido is None:
        posible = Path(cliente_o_archivo)
        if posible.is_file():
            es_zip = posible.suffix.lower() == ".zip"
            elegido = {
                "cliente": _nombre_cliente_de_archivo(posible.name),
                "clave": _clave_cliente(_nombre_cliente_de_archivo(posible.name)),
                "ruta_txt": None if es_zip else posible,
                "ruta_zip_multimedia": posible if (es_zip and _es_zip_con_multimedia(posible)) else None,
                "ruta_zip_texto": posible if (es_zip and not _es_zip_con_multimedia(posible)) else None,
                "archivo_chat": posible.name,
            }

    if elegido is None:
        raise FileNotFoundError(f"No se encontró el chat del grupo '{cliente_o_archivo}' en {carpeta}.")

    zip_multimedia: Optional[Path] = None
    if ruta_zip is not None:
        zp = Path(ruta_zip).resolve()
        if not zp.is_file():
            raise FileNotFoundError(f"No se encontró el archivo zip: {zp}")
        zip_multimedia = zp if _es_zip_con_multimedia(zp) else None
    else:
        zip_multimedia = elegido["ruta_zip_multimedia"]

    zip_para_leer = zip_multimedia or elegido["ruta_zip_texto"]
    texto_chat = _leer_texto_chat(elegido["ruta_txt"], zip_para_leer)
    msgs = _parsear_mensajes(texto_chat)

    sd_ontem, sd_origen = buscar_ultimo_saldo_chat(msgs, fecha_obj)

    dir_out = Path(salida_dir).resolve() if salida_dir else carpeta_salidas_cierre(dia_fmt)
    dir_out.mkdir(parents=True, exist_ok=True)
    nombre_limpio = re.sub(r"[^\w\-. ]+", "_", elegido["cliente"]).strip() or "CLIENTE"
    excel_nombre = f"CAIXA_{nombre_limpio}_{fecha_obj.strftime('%d.%m.%Y')}.xlsx"
    destino_excel = dir_out / excel_nombre

    ok, info_stdout, error_motor = _ejecutar_motor_subprocess(
        motor_path=motor_path,
        dia_fmt=dia_fmt,
        cliente_limpio=nombre_limpio,
        texto_chat=texto_chat,
        ruta_zip_multimedia=zip_multimedia,
        sd_ontem=sd_ontem,
        destino_excel=destino_excel,
        dir_trabajo_base=dir_out,
    )

    if not ok:
        dudas_fallo = [
            {
                "monto": None,
                "hora": "",
                "motivo": f"No se pudo armar la caja: {error_motor}",
                "archivo_foto": None,
            }
        ]
        resultado_fallo: Dict[str, Any] = {
            "dia": dia_fmt,
            "cliente": elegido["cliente"],
            "archivo_chat": elegido["archivo_chat"],
            "con_multimedia": zip_multimedia is not None,
            "total": 0.0,
            "total_enviamos_bs": 0.0,
            "total_enviou_brl": 0.0,
            "saldo_hoy": 0.0,
            "saldo_ayer": sd_ontem,
            "saldo_ayer_origen": sd_origen,
            "saldo_final": round(sd_ontem or 0.0, 2),
            "saldo_chat_noche": None,
            "bloques": [],
            "por_confirmar": dudas_fallo,
            "cantidad_dudas": len(dudas_fallo),
            "semaforo": "amarillo",
            "avisos_informativos": [],
            "excel_path": None,
            "excel_nombre": None,
            "comparacion": None,
        }
        json_path = _guardar_json_tablero(dir_out, fecha_obj, resultado_fallo, 0)
        resultado_fallo["json_path"] = str(json_path)
        return resultado_fallo

    bloques_res, total_enviamos_bs, total_enviou_brl, f62_excel = _leer_excel_generado(
        destino_excel,
        info_stdout.get("notas_por_bloque") or [],
    )

    saldo_ayer_final = (
        info_stdout["sd_ontem"]
        if info_stdout.get("sd_ontem") is not None
        else (f62_excel if f62_excel is not None else sd_ontem)
    )
    if saldo_ayer_final is not None:
        saldo_ayer_final = round(float(saldo_ayer_final), 2)

    saldo_bloques_sum = round(sum(b["saldo_bloque"] for b in bloques_res), 2)
    saldo_final = (
        round(float(info_stdout["calc_total"]), 2)
        if info_stdout.get("calc_total") is not None
        else round(saldo_bloques_sum + (saldo_ayer_final or 0.0), 2)
    )
    saldo_hoy = round(saldo_final - (saldo_ayer_final or 0.0), 2)
    saldo_chat_noche = (
        round(float(info_stdout["sd_hoy"]), 2)
        if info_stdout.get("sd_hoy") is not None
        else None
    )

    por_confirmar, avisos_info, repetidos = _construir_por_confirmar(
        avisos_motor=info_stdout.get("avisos") or [],
        msgs=msgs,
        fecha_obj=fecha_obj,
        con_multimedia=zip_multimedia is not None,
    )

    resultado: Dict[str, Any] = {
        "dia": dia_fmt,
        "cliente": elegido["cliente"],
        "archivo_chat": elegido["archivo_chat"],
        "con_multimedia": zip_multimedia is not None,
        "total": total_enviamos_bs,
        "total_enviamos_bs": total_enviamos_bs,
        "total_enviou_brl": total_enviou_brl,
        "saldo_hoy": saldo_hoy,
        "saldo_ayer": saldo_ayer_final,
        "saldo_ayer_origen": sd_origen,
        "saldo_final": saldo_final,
        "saldo_chat_noche": saldo_chat_noche,
        "bloques": bloques_res,
        "por_confirmar": por_confirmar,
        "cantidad_dudas": len(por_confirmar),
        "semaforo": "verde" if len(por_confirmar) == 0 else "amarillo",
        "avisos_informativos": avisos_info,
        "excel_path": str(destino_excel),
        "excel_nombre": destino_excel.name,
        "comparacion": None,
    }

    if ruta_real is not None:
        resultado["comparacion"] = comparar_con_real(resultado, ruta_real)

    json_path = _guardar_json_tablero(dir_out, fecha_obj, resultado, repetidos)
    resultado["json_path"] = str(json_path)
    return resultado


def armar_cierre_dia(
    dia: str,
    carpeta_chats: Optional[Union[str, Path]] = None,
    salida_dir: Optional[Union[str, Path]] = None,
    raiz: Optional[Path] = None,
) -> Dict[str, Any]:
    """Detecta todos los grupos con movimiento en el dia y arma la CAIXA de cada uno."""
    _, dia_fmt = normalizar_dia(dia)
    raiz_res = Path(raiz).resolve() if raiz else obtener_raiz()
    carpeta = Path(carpeta_chats).resolve() if carpeta_chats else carpeta_chats_por_defecto(raiz_res)

    activos = listar_grupos_con_movimiento(dia_fmt, carpeta_chats=carpeta, raiz=raiz_res)
    resultados: List[Dict[str, Any]] = []

    for g_info in activos:
        try:
            res = armar_caixa_grupo(
                dia=dia_fmt,
                cliente_o_archivo=g_info["cliente"],
                carpeta_chats=carpeta,
                salida_dir=salida_dir,
                raiz=raiz_res,
            )
            resultados.append(res)
        except Exception as err:
            resultados.append(
                {
                    "dia": dia_fmt,
                    "cliente": g_info["cliente"],
                    "archivo_chat": g_info["archivo_chat"],
                    "con_multimedia": g_info["tiene_multimedia"],
                    "total": 0.0,
                    "total_enviamos_bs": 0.0,
                    "total_enviou_brl": 0.0,
                    "saldo_hoy": 0.0,
                    "saldo_ayer": None,
                    "saldo_ayer_origen": None,
                    "saldo_final": 0.0,
                    "saldo_chat_noche": None,
                    "bloques": [],
                    "por_confirmar": [
                        {
                            "monto": None,
                            "hora": "",
                            "motivo": f"No se pudo armar la caja: {err}",
                            "archivo_foto": None,
                        }
                    ],
                    "cantidad_dudas": 1,
                    "semaforo": "amarillo",
                    "avisos_informativos": [],
                    "excel_path": None,
                    "excel_nombre": None,
                    "comparacion": None,
                }
            )

    sin_dudas = sum(1 for r in resultados if r["cantidad_dudas"] == 0)
    return {
        "dia": dia_fmt,
        "carpeta_chats": str(carpeta),
        "total_grupos": len(resultados),
        "grupos_sin_dudas": sin_dudas,
        "grupos_con_dudas": len(resultados) - sin_dudas,
        "grupos": resultados,
    }


def resolver_excel_seguro(dia: str, archivo: str) -> Path:
    """Resuelve de forma segura un Excel dentro de SAAS/salidas/<aaaa-mm-dd>/cierre/."""
    fecha_obj, _ = normalizar_dia(dia)
    base_dir = carpeta_salidas_base().resolve()
    nombre = Path(archivo).name
    if not nombre or nombre != archivo or not nombre.lower().endswith(".xlsx"):
        raise ValueError("Nombre de archivo Excel no permitido.")

    candidato = (base_dir / fecha_obj.strftime("%Y-%m-%d") / "cierre" / nombre).resolve()
    if not candidato.is_relative_to(base_dir):
        raise PermissionError("Ruta de archivo no permitida.")
    if not candidato.is_file():
        raise FileNotFoundError(f"No se encontró el Excel '{nombre}' para el {dia}.")
    return candidato

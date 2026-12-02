"""App 2 — Hoja por cliente (en español).

Arma la hoja estándar de un cliente de NC Vargas para un día concreto
reusando `RONALD/_analisis/llenar_cliente.py` (sin reescribir sus reglas).
Devuelve reales agrupados por precio, totales en bolivianos, lista POR CONFIRMAR
(incluidos pagos QR sin monto escrito en texto) y la ruta del Excel armado.

No envía mensajes, no paga ni entra a bancos: solo arma, propone y muestra.
"""
import datetime
import glob as _glob_stdlib
import importlib.util
import os
import re
import tempfile
import threading
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import quote
from zipfile import BadZipFile

import openpyxl
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from openpyxl.utils.exceptions import InvalidFileException
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError

router = APIRouter(prefix="/api/hoja", tags=["Hoja por Cliente"])

_LLENAR_LOCK = threading.Lock()
_MOD_CACHE: Dict[str, Any] = {}

_COLUMNAS_REALES = "CDEFGHIJ"
_MAX_FILAS_EXCEL = 83  # filas 4..86 inclusive
_MAX_HOJA_REAL_BYTES = 10 * 1024 * 1024
_FECHA_OPT = r"(?:\s+\d{1,2}\s*[-/.,_]\s*\d{2}(?:[-/.,]\d{2,4})?)?\s*$"

# Catálogo verificado de clientes (alineado con probar_18_hojas.py y COMO_SE_LLENA.md)
# Cada tupla: (nombre_visible, regex_etiqueta, prefijo_chat_opcional)
_CATALOGO_CLIENTES: List[Tuple[str, str, Optional[str]]] = [
    ("YANAILDE", r"yanailde", "yanailde"),
    ("MARCOS MEZA", r"^\s*marcos m(eza)?" + _FECHA_OPT, "marcos meza"),
    ("STALIN", r"^\s*stalin" + _FECHA_OPT, None),
    ("ADRIANO", r"^\s*adriano" + _FECHA_OPT, None),
    ("LUIZ HENRIQUE", r"^\s*lui[sz] h(enrique)?" + _FECHA_OPT, None),
    ("MARCOS VINICIUS", r"^\s*marcos vinicius" + _FECHA_OPT, None),
    ("FABRICIO", r"^\s*fabricio( amori(m)?)?" + _FECHA_OPT, None),
    ("LAZZARO", r"^\s*lazzaro" + _FECHA_OPT, None),
    ("DENIS", r"^\s*denis( zu[ñn]iga)?" + _FECHA_OPT, None),
    ("ALEX", r"^\s*alex" + _FECHA_OPT, None),
    ("EDINALDO", r"^\s*edinaldo( moraes)?" + _FECHA_OPT, None),
    ("FERNANDA", r"^\s*fernanda( maria)?" + _FECHA_OPT, "fernanda"),
    ("HILLARY", r"^\s*hillary" + _FECHA_OPT, None),
    ("J", r"^\s*j([-.]nc)?" + _FECHA_OPT, None),
    ("JAIRO", r"^\s*jairo" + _FECHA_OPT, None),
    ("MARCIEL", r"^\s*marciel" + _FECHA_OPT, None),
    ("MARCOS 2", r"^\s*marcos 2" + _FECHA_OPT, None),
    ("HELIO", r"^\s*helio" + _FECHA_OPT, "helio"),
    ("KARINA", r"^\s*karina" + _FECHA_OPT, "karina"),
    ("LIDIANE", r"^\s*lidiane" + _FECHA_OPT, "lidiane"),
    ("DANIEL CHAGAS", r"^\s*daniel( chagas)?" + _FECHA_OPT, "daniel chagas"),
    ("JOSÉ ALBERTO", r"^\s*jos[eé] alberto" + _FECHA_OPT, "jose alberto"),
    ("SAMUEL", r"^\s*samuel" + _FECHA_OPT, None),
    ("SMK", r"^\s*smk" + _FECHA_OPT, None),
    ("ARTHUR D", r"^\s*arthur( d)?" + _FECHA_OPT, None),
    ("MARCO D", r"^\s*marco(?:s)?\s*(?:d|dolar)" + _FECHA_OPT, None),
    ("RAYSSA", r"^\s*rayssa" + _FECHA_OPT, None),
    ("RAI", r"^\s*rai" + _FECHA_OPT, None),
    ("ORION", r"^\s*orion" + _FECHA_OPT, None),
    ("SHEILA", r"^\s*sheila" + _FECHA_OPT, None),
    ("REI DO CAMBIO", r"^\s*re[ií] do(?:\s+c[aâ]mbios?)?" + _FECHA_OPT, None),
]

_ESTADOS_PRECIO_TEXTO: Dict[str, str] = {
    "OK_HORA_BASS": "Precio asignado por hora del depósito",
    "OK_HORA_CHAT": "Precio asignado por hora del chat",
    "POR_CONFIRMAR_DIA_ANT": "Por confirmar (llegó otro día sin hora en el chat)",
    "SIN_EVENTOS": "Sin precio disponible para este día",
}

_TIPOS_DUDA_MONTO = {
    "sin_precio",
    "pix_sin_precio",
    "pix_dia_anterior",
    "sin_chat",
    "sin_chat_del_dia",
    "pago_qr_sin_texto",
    "mas_de_8_precios",
    "limite_filas_excel",
}


class ArmarHojaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cliente: str = Field(..., min_length=1, description="Nombre del cliente")
    dia: str = Field(
        ...,
        min_length=6,
        validation_alias=AliasChoices("dia", "fecha"),
        description="Día en formato dd.mm.aaaa, aaaa-mm-dd o dd/mm/aaaa",
    )
    chat: Optional[str] = Field(
        default=None,
        description="Solo el nombre de archivo del chat dentro de la carpeta de chats",
    )


def _normalizar_texto(texto: str) -> str:
    sin_tildes = "".join(
        ch for ch in unicodedata.normalize("NFKD", texto or "")
        if not unicodedata.combining(ch)
    )
    return re.sub(r"\s+", " ", sin_tildes).strip().lower()


def _limpiar_nombre_archivo(texto: str) -> str:
    limpio = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', " ", (texto or "").strip())
    limpio = re.sub(r"\s+", " ", limpio).strip(" .")
    return limpio or "CLIENTE"


def obtener_raiz() -> Path:
    """Devuelve la raíz del proyecto donde vive `RONALD/`."""
    env_raiz = os.getenv("BRASILBANCO_RAIZ")
    if env_raiz:
        return Path(env_raiz).resolve()
    candidato = Path(__file__).resolve().parent.parent
    if (candidato / "RONALD").is_dir():
        return candidato
    actual = candidato
    while True:
        if (actual / "RONALD" / "_analisis" / "llenar_cliente.py").is_file():
            return actual
        padre = actual.parent
        if padre == actual:
            break
        actual = padre
    return candidato


def obtener_dir_ronald() -> Path:
    return obtener_raiz() / "RONALD"


def cargar_llenar_cliente() -> Any:
    """Importa dinámicamente el armador verificado de hoja por cliente."""
    ron_dir = obtener_dir_ronald()
    script = ron_dir / "_analisis" / "llenar_cliente.py"
    if not script.is_file():
        raise FileNotFoundError("No encontré los archivos necesarios para armar la hoja.")
    clave = str(script.resolve())
    mod = _MOD_CACHE.get(clave)
    if mod is None:
        spec = importlib.util.spec_from_file_location("brasilbanco_llenar_cliente", str(script))
        if spec is None or spec.loader is None:
            raise RuntimeError("No se pudo iniciar el armador de hojas.")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MOD_CACHE[clave] = mod
    mod.RON = str(ron_dir)
    mod.PLANTILLA = str(ron_dir / "MARCOS MEZA 27.11.2026.xlsx")
    return mod


def normalizar_fecha(fecha: str) -> Tuple[int, int, int, str, str]:
    """Valida y normaliza una fecha a (dd, mm, yyyy, 'dd.mm.yyyy', 'yyyy-mm-dd')."""
    txt = (fecha or "").strip()
    m_iso = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", txt)
    if m_iso:
        yyyy, mm, dd = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
    else:
        m_dmy = re.fullmatch(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})", txt)
        if not m_dmy:
            raise ValueError("La fecha no es válida. Usa día/mes/año (por ejemplo 28/11/2026).")
        dd, mm, yyyy = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
        if yyyy < 100:
            yyyy += 2000
    try:
        dt = datetime.date(yyyy, mm, dd)
    except ValueError as exc:
        raise ValueError("La fecha elegida no existe en el calendario.") from exc
    return dt.day, dt.month, dt.year, f"{dt.day:02d}.{dt.month:02d}.{dt.year:04d}", dt.isoformat()


def _buscar_entrada_catalogo(cliente: str) -> Optional[Tuple[str, str, Optional[str]]]:
    objetivo = _normalizar_texto(cliente)
    for item in _CATALOGO_CLIENTES:
        if _normalizar_texto(item[0]) == objetivo:
            return item
    for item in _CATALOGO_CLIENTES:
        nom_norm = _normalizar_texto(item[0])
        if len(nom_norm) >= 4 and objetivo.startswith(nom_norm + " "):
            if nom_norm == "marcos" and objetivo not in ("marcos",):
                continue
            return item
    return None


def resolver_regex_cliente(cliente: str) -> str:
    entrada = _buscar_entrada_catalogo(cliente)
    if entrada:
        return entrada[1]
    base = re.escape(_normalizar_texto(cliente))
    return r"^\s*" + base + _FECHA_OPT


def resolver_chat_cliente(cliente: str, chat_explicito: Optional[str] = None) -> Optional[Path]:
    """Resuelve el chat del cliente. Si se indica `chat_explicito`, acepta SOLO un nombre en `RONALD/_chats/`."""
    chats_dir = (obtener_dir_ronald() / "_chats").resolve()
    if chat_explicito is not None and chat_explicito.strip():
        nombre = chat_explicito.strip()
        if Path(nombre).name != nombre or ".." in nombre or "/" in nombre or "\\" in nombre:
            raise ValueError("El chat debe ser solo el nombre del archivo, sin carpetas.")
        if not nombre.lower().endswith(".txt"):
            raise ValueError("El archivo del chat debe ser un archivo de texto (.txt).")
        if not chats_dir.is_dir():
            raise ValueError("No encontré el chat de ese cliente.")
        en_chats = (chats_dir / nombre).resolve()
        if en_chats == chats_dir or not en_chats.is_relative_to(chats_dir) or not en_chats.is_file():
            raise ValueError("No encontré el chat de ese cliente.")
        return en_chats

    if not chats_dir.is_dir():
        return None

    entrada = _buscar_entrada_catalogo(cliente)
    prefijo = entrada[2] if entrada else None
    objetivo = _normalizar_texto(cliente)

    archivos = sorted(chats_dir.glob("*.txt"))
    if prefijo:
        for arch in archivos:
            stem_norm = _normalizar_texto(arch.stem)
            if stem_norm.startswith(prefijo):
                return arch.resolve()
    for arch in archivos:
        stem_norm = _normalizar_texto(arch.stem)
        antes_nc = stem_norm.split("- nc")[0].strip()
        if antes_nc == objetivo:
            return arch.resolve()
    return None


def _archivos_bass_historico(ron_dir: Path) -> List[str]:
    wx_dir = ron_dir / "_whatsapp_excel"
    if not wx_dir.is_dir():
        return []
    return sorted(
        f for f in _glob_stdlib.glob(str(wx_dir / "*.xlsx"))
        if os.path.basename(f).lower().startswith("bass") and " al " not in os.path.basename(f).lower()
    )


def _leer_pix_desde_archivos(
    lc: Any,
    archivos: List[str],
    pat: str,
    dia: Tuple[int, int],
) -> Tuple[List[Any], int]:
    """Lee y deduplica Pix desde una lista explícita de Excel reusando las funciones de `llenar_cliente`."""
    out = []
    for f in sorted(archivos):
        bn = os.path.basename(f)
        bn_low = bn.lower()
        wb = openpyxl.load_workbook(f, data_only=True)
        try:
            for w in wb:
                for i, r in enumerate(w.iter_rows(values_only=True), 1):
                    r = list(r)
                    for j, v in enumerate(r):
                        if isinstance(v, str) and re.search(pat, v.lower()):
                            m = lc.monto(r, j)
                            if not m:
                                continue
                            d = lc.dia_de(v)
                            if d is None:
                                if dia not in lc.dias_de(bn) or " al " in bn_low:
                                    continue
                            elif d != dia:
                                continue
                            hmin, hstr, fpix = lc.hora_de_fila(r, j)
                            out.append((m, bn, w.title, i, v.strip(), hmin, hstr, fpix))
        finally:
            wb.close()
    por_arch: Dict[str, Counter] = defaultdict(Counter)
    for x in out:
        por_arch[x[1]][x[0]] += 1
    maxi: Counter = Counter()
    for c in por_arch.values():
        for m, n in c.items():
            maxi[m] = max(maxi[m], n)
    usados: Counter = Counter()
    unicos = []
    for x in out:
        if usados[x[0]] < maxi[x[0]]:
            usados[x[0]] += 1
            unicos.append(x)
    return unicos, len(out) - len(unicos)


def _decidir_fuente_bass(ron_dir: Path, mm: int, lc: Any) -> str:
    drive_dir = ron_dir / "_drive_noviembre"
    tiene_mes_en_drive = False
    if drive_dir.is_dir():
        for ruta in drive_dir.glob("*.xlsx"):
            dias = lc.dias_de(ruta.name)
            if any(m == mm for _, m in dias):
                tiene_mes_en_drive = True
                break
    if tiene_mes_en_drive:
        return "noviembre"
    if _archivos_bass_historico(ron_dir):
        return "historico"
    return "noviembre"


def _anio_de_archivo(ruta: Path) -> int:
    """Obtiene el año desde el nombre del archivo o desde su fecha de modificación."""
    nombre = ruta.name
    m4 = re.search(r"(?<!\d)(20\d{2})(?!\d)", nombre)
    if m4:
        return int(m4.group(1))
    m2 = re.search(r"\d{1,2}\s*[-/.]\s*\d{2}\s*[-/.]\s*(\d{2})(?:\D|$)", nombre)
    if m2:
        return 2000 + int(m2.group(1))
    try:
        return datetime.date.fromtimestamp(ruta.stat().st_mtime).year
    except OSError:
        return datetime.date.today().year


def _listar_dias_disponibles(ron_dir: Path, lc: Any) -> List[str]:
    fechas: Set[datetime.date] = set()
    drive_dir = ron_dir / "_drive_noviembre"
    if drive_dir.is_dir():
        for ruta in drive_dir.glob("*.xlsx"):
            if " al " in ruta.name.lower():
                continue
            anio = _anio_de_archivo(ruta)
            for d, m in lc.dias_de(ruta.name):
                try:
                    fechas.add(datetime.date(anio, m, d))
                except ValueError:
                    pass
    for ruta_str in _archivos_bass_historico(ron_dir):
        ruta = Path(ruta_str)
        anio = _anio_de_archivo(ruta)
        for d, m in lc.dias_de(ruta.name):
            try:
                fechas.add(datetime.date(anio, m, d))
            except ValueError:
                pass
    return [f"{f.day:02d}.{f.month:02d}.{f.year:04d}" for f in sorted(fechas, reverse=True)]


def _extraer_montos_mensaje_cliente(lc: Any, texto: str) -> List[float]:
    """Aplica la misma regla de lectura de pagos en texto que `llenar_cliente.extraer_pagos_chat`."""
    tl = texto.lower()
    if any(k in tl for k in ("devemos", "debemos", "saldo", "bom dia", "encerrando", "❌")):
        return []
    hallados: List[float] = []
    for ln in texto.splitlines():
        ls = ln.strip()
        if not ls:
            continue
        ms_a = list(re.finditer(r"[\d.,]+\s*[xX×*]\s*[\d.,]+\s*=\s*([\d.,]+)(?:\s*(?:bs|bob|bolivianos))?", ls, re.I))
        if ms_a:
            for m in ms_a:
                v = lc._norm_num(m.group(1))
                if v is not None and 10 <= v <= 500000:
                    hallados.append(v)
            continue
        mb = re.fullmatch(r"(?:bs\.?\s*)?([\d.,]+)(?:\s*(?:bs\.?|bob|bolivianos))?", ls, re.I)
        if mb:
            v = lc._norm_num(mb.group(1))
            has_unit = bool(re.search(r"(?:bs|bob|bolivianos)", ls, re.I))
            if v is not None and 10 <= v <= 500000 and (has_unit or v not in (2024, 2025, 2026, 2027)):
                hallados.append(v)
    return hallados


def _limpiar_fechas_y_horas(texto: str) -> str:
    """Quita fechas (dd/mm, dd/mm/aaaa, dd-mm) y horas (hh:mm) antes de leer montos de saldo."""
    sin_hora = re.sub(r"(?<!\d)\d{1,2}:\d{2}(?::\d{2})?(?!\d)", " ", texto)
    sin_fecha = re.sub(r"(?<!\d)\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?(?!\d)", " ", sin_hora)
    return sin_fecha


def _extraer_saldo_anterior_con_signo(
    lc: Any,
    ruta_chat: Path,
    fecha_dot: str,
) -> Tuple[Optional[float], Optional[str], Optional[int]]:
    """Busca el último saldo de días anteriores en el chat respetando su signo real.

    Convención de la hoja (M14 = enviado - debido):
    - «devemos» / «debemos» (nosotros debemos al cliente) -> signo negativo.
    - «cliente deve» / «cliente debe» (cliente nos debe) -> signo positivo.
    - «saldo» con signo explícito pegado al número (-/+): respeta el signo escrito.
    Devuelve (saldo_con_signo, fecha_dd.mm.aaaa, dias_de_diferencia).
    """
    msgs = lc._leer_mensajes_chat(str(ruta_chat))
    dd, mm, yyyy, _, _ = normalizar_fecha(fecha_dot)
    fecha_obj = datetime.date(yyyy, mm, dd)

    fechas_ant = sorted(
        {
            f
            for f in (lc._fecha_segura(m["dmy"]) for m in msgs)
            if f is not None and f < fecha_obj
        },
        reverse=True,
    )
    for f_ant in fechas_ant:
        saldo_dia: Optional[float] = None
        for msg in msgs:
            if lc._fecha_segura(msg["dmy"]) != f_ant:
                continue
            if not lc._es_autor(msg["autor"], lc._AUTORES_SALDO):
                continue
            txt = msg["texto"]
            tl = txt.lower()
            es_cliente_debe = ("cliente deve" in tl) or ("cliente debe" in tl)
            es_devemos = ("devemos" in tl) or ("debemos" in tl)
            es_saldo = ("saldo" in tl) and not ("do saldo" in tl)
            if not (es_cliente_debe or es_devemos or es_saldo):
                continue
            parte = txt.split("=")[-1] if "=" in txt else txt
            parte_limpia = _limpiar_fechas_y_horas(parte)
            nums = re.findall(r"(?<!\d)-?\d[\d.,]*", parte_limpia)
            if not nums:
                continue
            raw_num = nums[0] if "=" in txt else nums[-1]
            neg_explicito = raw_num.startswith("-")
            val = lc._norm_num(raw_num.lstrip("-"))
            if val is None:
                continue
            if abs(val) < 1e-9:
                saldo_dia = 0.0
            elif es_cliente_debe:
                saldo_dia = round(abs(val), 2)
            elif es_devemos:
                saldo_dia = round(-abs(val), 2)
            else:
                saldo_dia = round(-abs(val) if neg_explicito else abs(val), 2)
        if saldo_dia is not None:
            f_dot_ant = f"{f_ant.day:02d}.{f_ant.month:02d}.{f_ant.year:04d}"
            return saldo_dia, f_dot_ant, (fecha_obj - f_ant).days
    return None, None, None


def _detectar_pagos_qr_sin_texto(
    lc: Any,
    msgs_dia: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], int]:
    """Detecta pagos por foto QR de PAGAMENTOS sin monto escrito del cliente.

    Si en una ráfaga de fotos hay pagos con texto y además fotos QR sobrantes
    sin texto, los QR sobrantes quedan registrados como POR CONFIRMAR.
    Devuelve (lista_por_confirmar, cantidad_mensajes_eliminados).
    """
    por_confirmar: List[Dict[str, Any]] = []
    eliminados = 0
    pendientes_texto: List[Tuple[float, int]] = []
    cliente_mando_media = False
    ultimo_autor_cli = ""
    hora_ultimo_cli = ""

    i = 0
    n = len(msgs_dia)
    while i < n:
        msg = msgs_dia[i]
        autor = msg["autor"]
        txt = msg["texto"]
        tl = txt.lower()
        n_media = tl.count("<multimedia omitido>") + tl.count("(archivo adjunto)")

        if "PAGAMENTOS" in autor.upper():
            if "qr vencido" in tl and pendientes_texto and (msg["hora_min"] - pendientes_texto[-1][1]) <= 10:
                pendientes_texto.pop()
                cliente_mando_media = False
                i += 1
                continue
            if n_media > 0:
                fotos_rafaga = n_media
                hora_ini = msg["hora_str"]
                min_prev = msg["hora_min"]
                j = i + 1
                while j < n:
                    sig = msgs_dia[j]
                    if "PAGAMENTOS" not in sig["autor"].upper():
                        break
                    sig_tl = sig["texto"].lower()
                    sig_media = sig_tl.count("<multimedia omitido>") + sig_tl.count("(archivo adjunto)")
                    if sig_media > 0 and (sig["hora_min"] - min_prev) <= 2:
                        fotos_rafaga += sig_media
                        min_prev = sig["hora_min"]
                        j += 1
                    else:
                        break

                est_pagos = (
                    max(1, fotos_rafaga // 2)
                    if (fotos_rafaga >= 2 or cliente_mando_media or pendientes_texto)
                    else 0
                )
                consumidos = min(len(pendientes_texto), est_pagos) if pendientes_texto else 0
                for _ in range(consumidos):
                    pendientes_texto.pop(0)

                sobrantes = est_pagos - consumidos
                if sobrantes > 0:
                    fotos_sin_texto = max(fotos_rafaga - (consumidos * 2), 1)
                    if consumidos > 0:
                        detalle = (
                            f"PAGAMENTOS envió {fotos_rafaga} foto(s) a las {hora_ini}: "
                            f"{consumidos} corresponde(n) a monto(s) escrito(s), pero sobran "
                            f"{fotos_sin_texto} foto(s) (~{sobrantes} pago(s) QR sin texto)."
                        )
                    else:
                        detalle = (
                            f"PAGAMENTOS envió {fotos_rafaga} foto(s) a las {hora_ini} "
                            f"sin un monto en Bs escrito en el chat (~{sobrantes} pago(s))."
                        )
                    if hora_ultimo_cli:
                        detalle += f" Pedido previo del cliente a las {hora_ultimo_cli}."
                    detalle += " Revisa el comprobante en WhatsApp y anota el monto en la columna de enviados."
                    por_confirmar.append(
                        {
                            "tipo": "pago_qr_sin_texto",
                            "hora": hora_ini,
                            "titulo": "Pago QR sin monto escrito",
                            "detalle": detalle,
                            "fotos": fotos_sin_texto,
                            "pagos_estimados": sobrantes,
                            "autor_cliente": ultimo_autor_cli,
                        }
                    )

                cliente_mando_media = False
                hora_ultimo_cli = ""
                i = j
                continue
            i += 1
            continue

        if lc._es_autor(autor, lc._AUTORES_EMPRESA):
            i += 1
            continue

        if "se eliminó este mensaje" in tl or "se elimino este mensaje" in tl or "esperando este mensaje" in tl:
            eliminados += 1
        if n_media > 0:
            cliente_mando_media = True
            ultimo_autor_cli = autor
            hora_ultimo_cli = msg["hora_str"]
        for val in _extraer_montos_mensaje_cliente(lc, txt):
            pendientes_texto.append((val, msg["hora_min"]))
        i += 1

    return por_confirmar, eliminados


def _construir_bloques_y_totales(
    asig: List[Tuple[Any, Optional[float], str]],
    tasas_usadas: List[float],
) -> Tuple[List[Dict[str, Any]], float, List[Dict[str, Any]], List[str]]:
    """Agrupa Pix por su precio real sin mezclar depósitos sin tasa ni valorizar >8 tasas con B4.

    Devuelve (bloques_precio, debe_bs, dudas_extra, avisos_extra).
    """
    dudas_extra: List[Dict[str, Any]] = []
    avisos_extra: List[str] = []

    tasas_excel = tasas_usadas[:8]
    bloques_por_tasa: Dict[Optional[float], Dict[str, Any]] = {}

    for idx, t in enumerate(tasas_usadas):
        en_excel = idx < 8
        bloques_por_tasa[t] = {
            "columna": _COLUMNAS_REALES[idx] if en_excel else None,
            "celda_precio": f"B{4 + idx}" if en_excel else None,
            "precio": t,
            "en_excel": en_excel,
            "pix": [],
        }

    for x, t, est in asig:
        clave_t = t if t is not None else None
        if clave_t not in bloques_por_tasa:
            bloques_por_tasa[clave_t] = {
                "columna": "C" if (clave_t is None and not tasas_excel) else None,
                "celda_precio": "B4" if (clave_t is None and not tasas_excel) else None,
                "precio": clave_t,
                "en_excel": clave_t is None and not tasas_excel,
                "pix": [],
            }
        bloques_por_tasa[clave_t]["pix"].append(
            {
                "monto": round(float(x[0]), 2),
                "archivo": x[1],
                "pestana": x[2],
                "fila": x[3],
                "etiqueta": x[4],
                "hora": x[6] or "",
                "estado": est,
                "estado_texto": _ESTADOS_PRECIO_TEXTO.get(est, est),
            }
        )

    bloques_precio: List[Dict[str, Any]] = []
    orden_claves: List[Optional[float]] = list(tasas_usadas)
    if None in bloques_por_tasa:
        orden_claves.append(None)

    for clave_t in orden_claves:
        blk = bloques_por_tasa.get(clave_t)
        if not blk or (not blk["pix"] and clave_t is None):
            continue
        tot_r = round(sum(p["monto"] for p in blk["pix"]), 2)
        tot_bs = round(tot_r * clave_t, 2) if clave_t is not None else 0.0
        bloques_precio.append(
            {
                "columna": blk["columna"] or "Sin col.",
                "celda_precio": blk["celda_precio"],
                "precio": clave_t,
                "en_excel": blk["en_excel"],
                "cantidad_pix": len(blk["pix"]),
                "total_reales": tot_r,
                "total_bs": tot_bs,
                "pix": blk["pix"],
            }
        )

    if None in bloques_por_tasa and tasas_excel and bloques_por_tasa[None]["pix"]:
        n_sin = len(bloques_por_tasa[None]["pix"])
        dudas_extra.append(
            {
                "tipo": "pix_sin_precio",
                "hora": "",
                "titulo": f"{n_sin} depósito(s) sin precio asignado",
                "detalle": (
                    f"Hay {n_sin} depósito(s) en reales sin precio confirmado. Se separaron aparte para no "
                    "mezclarlos con otro precio; revisa qué precio les corresponde antes de cerrar."
                ),
            }
        )

    if len(tasas_usadas) > 8:
        n_extra_pix = sum(len(bloques_por_tasa[t]["pix"]) for t in tasas_usadas[8:])
        msg_8 = (
            f"Se encontraron {len(tasas_usadas)} precios distintos en el día; la plantilla Excel admite hasta 8 "
            f"(columnas C a J). Quedaron {n_extra_pix} depósito(s) fuera del Excel para no asignarles un precio equivocado."
        )
        avisos_extra.append(msg_8)
        dudas_extra.append(
            {
                "tipo": "mas_de_8_precios",
                "hora": "",
                "titulo": "Más de 8 precios en el mismo día",
                "detalle": msg_8,
            }
        )

    debe_bs = round(sum(x[0] * t for x, t, _ in asig if t is not None), 2)
    return bloques_precio, debe_bs, dudas_extra, avisos_extra


def _evaluar_estado_saldo(
    debe_bs: float,
    enviado_bs: float,
    por_confirmar: List[Dict[str, Any]],
) -> Tuple[float, str]:
    diferencia_bs = round(enviado_bs - debe_bs, 2)
    tiene_dudas_monto = any(item.get("tipo") in _TIPOS_DUDA_MONTO for item in por_confirmar)
    if abs(diferencia_bs) < 1.0:
        if tiene_dudas_monto:
            return diferencia_bs, "Pendiente de confirmar"
        return diferencia_bs, "Cuadrada (cerrada)"
    if diferencia_bs < 0:
        return diferencia_bs, "Debemos al cliente"
    return diferencia_bs, "El cliente nos debe"


def comparar_con_hoja_real(resultado: Dict[str, Any], ruta_real: Path) -> Dict[str, Any]:
    """Compara el resultado armado contra una hoja Excel real (misma lógica de llenar_cliente.py)."""
    wb = openpyxl.load_workbook(str(ruta_real), data_only=True)
    try:
        wr = wb.active

        h_reales = sorted(
            round(float(wr[f"{c}{r}"].value), 2)
            for c in _COLUMNAS_REALES
            for r in range(4, 87)
            if isinstance(wr[f"{c}{r}"].value, (int, float)) and not isinstance(wr[f"{c}{r}"].value, bool)
        )
        d_armados = sorted(
            round(float(px["monto"]), 2)
            for blk in resultado["bloques_precio"]
            for px in blk["pix"]
        )

        falta = list(h_reales)
        sobra: List[float] = []
        for val in d_armados:
            if val in falta:
                falta.remove(val)
            else:
                sobra.append(val)

        real_pares: List[List[Any]] = []
        a30_calc = 0.0
        for ci, col in enumerate(_COLUMNAS_REALES):
            tr = wr[f"B{4 + ci}"].value
            tr_f = float(tr) if isinstance(tr, (int, float)) and not isinstance(tr, bool) else None
            for r in range(4, 87):
                v = wr[f"{col}{r}"].value
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    real_pares.append([round(float(v), 2), tr_f, False])
                    if tr_f is not None:
                        a30_calc += float(v) * tr_f

        arm_pares: List[Tuple[float, Optional[float]]] = [
            (round(float(px["monto"]), 2), blk["precio"])
            for blk in resultado["bloques_precio"]
            for px in blk["pix"]
        ]
        aciertos = 0
        comparados = 0
        usados_arm = [False] * len(arm_pares)
        for idx, (xv, t) in enumerate(arm_pares):
            if t is None:
                continue
            for p in real_pares:
                if not p[2] and p[0] == xv and p[1] is not None and abs(t - p[1]) < 1e-6:
                    p[2] = True
                    usados_arm[idx] = True
                    comparados += 1
                    aciertos += 1
                    break
        for idx, (xv, _t) in enumerate(arm_pares):
            if usados_arm[idx]:
                continue
            for p in real_pares:
                if not p[2] and p[0] == xv:
                    p[2] = True
                    comparados += 1
                    break

        a30_r_val = wr["A30"].value
        a30_real = (
            round(float(a30_r_val), 2)
            if isinstance(a30_r_val, (int, float)) and not isinstance(a30_r_val, bool)
            else round(a30_calc, 2)
        )
        a30_arm = float(resultado["totales"]["debe_bs"])

        p_real = [
            float(wr[f"P{r}"].value)
            for r in range(4, 87)
            if isinstance(wr[f"P{r}"].value, (int, float)) and not isinstance(wr[f"P{r}"].value, bool)
        ]
        p_rem = [round(v, 2) for v in p_real]
        p_hall = 0
        p_vals = resultado["pagos_bs"]["valores_columna_p"]
        for pv in p_vals:
            rv = round(float(pv), 2)
            if rv in p_rem:
                p_rem.remove(rv)
                p_hall += 1
        n11_r_val = wr["N11"].value
        n11_real = (
            round(float(n11_r_val), 2)
            if isinstance(n11_r_val, (int, float)) and not isinstance(n11_r_val, bool)
            else round(sum(p_real), 2)
        )
        n11_arm = round(sum(p_vals), 2)
    finally:
        wb.close()

    return {
        "archivo_real": ruta_real.name,
        "resultado": "IGUAL" if not falta and not sobra else "DISTINTA",
        "reales_real_cantidad": len(h_reales),
        "reales_real_total": round(sum(h_reales), 2),
        "reales_armada_cantidad": len(d_armados),
        "reales_armada_total": round(sum(d_armados), 2),
        "falta_en_armada": falta,
        "sobra_en_armada": sobra,
        "taxas_aciertos": aciertos,
        "taxas_comparados": comparados,
        "a30_real": a30_real,
        "a30_armada": a30_arm,
        "a30_diferencia": round(a30_arm - a30_real, 2),
        "pagos_p_hallados": p_hall,
        "pagos_p_real_total": len(p_real),
        "n11_real": n11_real,
        "n11_armada": n11_arm,
    }


def _escribir_excel_hoja(
    plantilla: Path,
    ruta_excel: Path,
    bloques_precio: List[Dict[str, Any]],
    p_vals: List[float],
) -> Tuple[int, int]:
    """Escribe la plantilla Excel y devuelve (pix_fuera_limite, pagos_fuera_limite)."""
    wb = openpyxl.load_workbook(str(plantilla))
    pix_fuera = 0
    pagos_fuera = 0
    try:
        ws = wb.active
        for r in range(4, 87):
            for c in "CDEFGHIJP":
                ws[f"{c}{r}"] = None
        for r in range(4, 12):
            ws[f"B{r}"] = 1

        hay_con_precio = any(blk["en_excel"] and blk["precio"] is not None for blk in bloques_precio)
        if not hay_con_precio:
            ws["B4"] = None

        for blk in bloques_precio:
            if not blk["en_excel"]:
                continue
            col = blk["columna"]
            celda_precio = blk["celda_precio"]
            if celda_precio and blk["precio"] is not None:
                ws[celda_precio] = blk["precio"]
            if col not in _COLUMNAS_REALES:
                continue
            pix_lista = blk["pix"]
            for k, px in enumerate(pix_lista[:_MAX_FILAS_EXCEL]):
                ws[f"{col}{4 + k}"] = px["monto"]
            if len(pix_lista) > _MAX_FILAS_EXCEL:
                pix_fuera += len(pix_lista) - _MAX_FILAS_EXCEL

        for k, pv in enumerate(p_vals[:_MAX_FILAS_EXCEL]):
            ws[f"P{4 + k}"] = pv
        if len(p_vals) > _MAX_FILAS_EXCEL:
            pagos_fuera = len(p_vals) - _MAX_FILAS_EXCEL

        ruta_excel.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(ruta_excel))
    finally:
        wb.close()
    return pix_fuera, pagos_fuera


def listar_clientes_y_dias() -> Dict[str, Any]:
    """Devuelve el catálogo de clientes y días disponibles en los archivos locales."""
    ron_dir = obtener_dir_ronald()
    lc = cargar_llenar_cliente()
    clientes: List[Dict[str, Any]] = []
    for nombre, _regex, _pref in _CATALOGO_CLIENTES:
        chat_path = resolver_chat_cliente(nombre)
        clientes.append(
            {
                "nombre": nombre,
                "tiene_chat": chat_path is not None,
                "chat_archivo": chat_path.name if chat_path else None,
            }
        )
    dias = _listar_dias_disponibles(ron_dir, lc)
    return {
        "clientes": clientes,
        "dias_disponibles": dias,
        "total_clientes": len(clientes),
    }


def armar_hoja_cliente(
    cliente: str,
    fecha: str,
    chat: Optional[str] = None,
    ruta_real: Optional[Path] = None,
) -> Dict[str, Any]:
    """Arma la hoja estándar de un cliente para un día reusando `llenar_cliente.py`."""
    ron_dir = obtener_dir_ronald()
    lc = cargar_llenar_cliente()

    dd, mm, _yyyy, fecha_dot, fecha_iso = normalizar_fecha(fecha)
    cliente_limpio = _limpiar_nombre_archivo(cliente).upper()
    pat = resolver_regex_cliente(cliente_limpio)
    dia_tup = (dd, mm)

    plantilla = Path(lc.PLANTILLA)
    if not plantilla.is_file():
        raise FileNotFoundError("No encontré la plantilla de Excel para armar la hoja.")

    fuente_efectiva = _decidir_fuente_bass(ron_dir, mm, lc)
    bass_hist = _archivos_bass_historico(ron_dir) if fuente_efectiva == "historico" else []

    # 1. Leer los Pix del Bass / Drive sin parchear glob.glob
    with _LLENAR_LOCK:
        lc.RON = str(ron_dir)
        lc.PLANTILLA = str(plantilla)
        if fuente_efectiva == "historico":
            pix_det, dup = _leer_pix_desde_archivos(lc, bass_hist, pat, dia_tup)
        else:
            pix_det, dup = lc.pix_del_drive_det(pat, dia_tup)

    # 2. Resolver chat del cliente y mensajes del día
    ruta_chat = resolver_chat_cliente(cliente_limpio, chat)
    chats_dir = ron_dir / "_chats"
    msgs_cli = lc.parsear_chat_dia(str(ruta_chat), fecha_dot) if ruta_chat else []
    chat_con_mensajes_dia = len(msgs_cli) > 0

    por_confirmar: List[Dict[str, Any]] = []
    avisos: List[str] = []

    # 3. Asignar precios (taxas) reusando `tasas_oficiales` y `asignar_taxas_pix`
    eventos, fuente_precios = lc.tasas_oficiales(
        fecha_dot,
        str(ruta_chat) if ruta_chat else None,
        str(chats_dir) if chats_dir.is_dir() else None,
    )
    asig = lc.asignar_taxas_pix(pix_det, dia_tup, eventos, msgs_cli if chat_con_mensajes_dia else None)

    tasas_usadas: List[float] = []
    for x, t, est in asig:
        if t is not None and t not in tasas_usadas:
            tasas_usadas.append(t)
        if est == "POR_CONFIRMAR_DIA_ANT":
            por_confirmar.append(
                {
                    "tipo": "pix_dia_anterior",
                    "hora": x[6] or "",
                    "monto_reales": round(float(x[0]), 2),
                    "precio_propuesto": t,
                    "titulo": f"Depósito de otro día sin hora en el chat (R$ {x[0]:,.2f})",
                    "detalle": (
                        f"El depósito de R$ {x[0]:.2f} ({x[4]}) llegó en una fecha anterior y no se pudo "
                        f"ubicar su hora en el chat. Se propuso el precio {t}; confírmalo antes de cerrar."
                    ),
                }
            )
    if not tasas_usadas and pix_det:
        por_confirmar.append(
            {
                "tipo": "sin_precio",
                "hora": "",
                "titulo": "No encontré el precio del día",
                "detalle": (
                    f"No apareció el aviso de precio del {fecha_dot} en los chats guardados. "
                    "Revisa el precio del día antes de cerrar la hoja."
                ),
            }
        )

    bloques_precio, debe_bs, dudas_bloques, avisos_bloques = _construir_bloques_y_totales(asig, tasas_usadas)
    por_confirmar.extend(dudas_bloques)
    avisos.extend(avisos_bloques)

    # 4. Pagos en bolivianos (columna P), saldo anterior con su signo y detección de pagos QR sin texto
    pagos_p: List[float] = []
    mult_pag = 0
    saldo_ayer: Optional[float] = None
    saldo_ayer_fecha: Optional[str] = None
    saldo_ayer_dias: Optional[int] = None
    p_vals: List[float] = []
    arrastre_incluido = False

    if ruta_chat:
        saldo_ayer, saldo_ayer_fecha, saldo_ayer_dias = _extraer_saldo_anterior_con_signo(lc, ruta_chat, fecha_dot)
        if chat_con_mensajes_dia:
            pagos_p, mult_pag, _saldo_legacy = lc.extraer_pagos_chat(str(ruta_chat), fecha_dot)
            qr_sin_texto, n_elim = _detectar_pagos_qr_sin_texto(lc, msgs_cli)
            por_confirmar.extend(qr_sin_texto)
            if n_elim > 0:
                avisos.append(
                    f"En el chat del {fecha_dot} hubo {n_elim} mensaje(s) eliminados o sin descargar; "
                    "si alguno correspondía a un monto, revísalo en el celular."
                )
        else:
            por_confirmar.append(
                {
                    "tipo": "sin_chat_del_dia",
                    "hora": "",
                    "titulo": "El chat guardado no tiene mensajes de este día",
                    "detalle": (
                        f"El chat guardado de {cliente_limpio} no tiene mensajes del {fecha_dot}. "
                        "Revisa los pagos en bolivianos en WhatsApp y anótalos a mano en la columna P."
                    ),
                }
            )

        if saldo_ayer is not None and abs(saldo_ayer) > 0 and (saldo_ayer_dias is None or saldo_ayer_dias <= 7):
            p_vals.append(saldo_ayer)
            arrastre_incluido = True
        p_vals.extend(pagos_p)
    else:
        por_confirmar.append(
            {
                "tipo": "sin_chat",
                "hora": "",
                "titulo": "No encontré el chat de este cliente",
                "detalle": (
                    f"No encontré un chat guardado para {cliente_limpio}. "
                    "Los reales del día ya están listos, pero debes anotar a mano los pagos en bolivianos (columna P)."
                ),
            }
        )

    # 5. Armar y guardar el Excel avisando si se superan las 83 filas de la plantilla
    pruebas_dir = ron_dir / "_pruebas"
    nombre_excel = f"{cliente_limpio} {fecha_dot} (armada).xlsx"
    ruta_excel = pruebas_dir / nombre_excel
    pix_fuera, pagos_fuera = _escribir_excel_hoja(plantilla, ruta_excel, bloques_precio, p_vals)

    if pix_fuera > 0 or pagos_fuera > 0:
        partes_lim = []
        if pix_fuera > 0:
            partes_lim.append(f"{pix_fuera} depósito(s) en reales")
        if pagos_fuera > 0:
            partes_lim.append(f"{pagos_fuera} pago(s) en bolivianos")
        msg_lim = (
            f"La plantilla Excel admite hasta {_MAX_FILAS_EXCEL} filas por columna; quedaron fuera del archivo "
            f"{' y '.join(partes_lim)}. Revísalo antes de cerrar."
        )
        avisos.append(msg_lim)
        por_confirmar.append(
            {
                "tipo": "limite_filas_excel",
                "hora": "",
                "titulo": "Exceso de filas en la plantilla Excel",
                "detalle": msg_lim,
            }
        )

    # 6. Calcular totales y estado del saldo (sin marcar Cuadrada si hay dudas pendientes)
    total_reales = round(sum(x[0] for x in pix_det), 2)
    enviado_bs = round(sum(p_vals), 2)
    diferencia_bs, estado_saldo = _evaluar_estado_saldo(debe_bs, enviado_bs, por_confirmar)

    try:
        ruta_relativa = str(ruta_excel.resolve().relative_to(obtener_raiz().resolve())).replace("\\", "/")
    except ValueError:
        ruta_relativa = str(ruta_excel.resolve()).replace("\\", "/")

    resultado: Dict[str, Any] = {
        "cliente": cliente_limpio,
        "fecha": fecha_dot,
        "fecha_iso": fecha_iso,
        "fuente_bass": fuente_efectiva,
        "fuente_precios": fuente_precios,
        "chat_usado": ruta_chat.name if (ruta_chat and chat_con_mensajes_dia) else None,
        "bloques_precio": bloques_precio,
        "pix_repetidos_descartados": dup,
        "pagos_bs": {
            "saldo_ayer": saldo_ayer,
            "saldo_ayer_fecha": saldo_ayer_fecha,
            "arrastre_incluido": arrastre_incluido,
            "pagos_dia": [round(float(v), 2) for v in pagos_p],
            "valores_columna_p": [round(float(v), 2) for v in p_vals],
            "total_pagos_dia_bs": round(sum(pagos_p), 2),
            "fotos_pagamentos": mult_pag,
            "pagos_estimados_por_foto": mult_pag // 2,
        },
        "totales": {
            "cantidad_pix": len(pix_det),
            "total_reales": total_reales,
            "debe_bs": debe_bs,
            "enviado_bs": enviado_bs,
            "diferencia_bs": diferencia_bs,
            "estado_saldo": estado_saldo,
        },
        "por_confirmar": por_confirmar,
        "avisos": avisos,
        "excel": {
            "ruta": ruta_relativa,
            "ruta_absoluta": str(ruta_excel.resolve()),
            "archivo": nombre_excel,
            "url_descarga": f"/api/hoja/descargar?archivo={quote(nombre_excel)}",
        },
        "comparacion_real": None,
    }

    if ruta_real is not None and Path(ruta_real).is_file():
        try:
            resultado["comparacion_real"] = comparar_con_hoja_real(resultado, Path(ruta_real))
        except (BadZipFile, InvalidFileException, KeyError, ValueError, OSError) as exc:
            raise ValueError("El archivo Excel que subiste está dañado o no es válido.") from exc

    return resultado


# ----------------------------------------------------
# RUTAS FASTAPI (/api/hoja/)
# ----------------------------------------------------
@router.get("/clientes")
def api_listar_clientes() -> Dict[str, Any]:
    """Lista los clientes conocidos y los días disponibles para armar hojas."""
    try:
        return listar_clientes_y_dias()
    except (FileNotFoundError, RuntimeError):
        raise HTTPException(
            status_code=500,
            detail="No encontré la carpeta de planillas para cargar los clientes.",
        )


@router.post("/armar")
async def api_armar_hoja(request: Request) -> Dict[str, Any]:
    """Arma la hoja estándar para un `cliente` y un `dia` (acepta JSON o formulario con hoja real `.xlsx`)."""
    ctype = (request.headers.get("content-type") or "").lower()
    ruta_tmp_real: Optional[Path] = None
    nom_real_subido: Optional[str] = None

    try:
        if "multipart/form-data" in ctype or "application/x-www-form-urlencoded" in ctype:
            form = await request.form()
            claves_permitidas = {"cliente", "dia", "fecha", "chat", "hoja_real"}
            extras = set(form.keys()) - claves_permitidas
            if extras:
                raise HTTPException(status_code=400, detail="Se enviaron datos no esperados en la solicitud.")
            cliente_val = str(form.get("cliente") or "").strip()
            dia_val = str(form.get("dia") or form.get("fecha") or "").strip()
            chat_raw = form.get("chat")
            chat_val = str(chat_raw).strip() if isinstance(chat_raw, str) and chat_raw.strip() else None
            payload = ArmarHojaRequest(cliente=cliente_val, dia=dia_val, chat=chat_val)

            archivo_real = form.get("hoja_real")
            if archivo_real is not None and hasattr(archivo_real, "read"):
                nom_real = Path(getattr(archivo_real, "filename", "") or "hoja_real.xlsx").name
                if not nom_real.lower().endswith(".xlsx"):
                    raise HTTPException(status_code=400, detail="La hoja real debe ser un archivo Excel (.xlsx).")
                contenido = await archivo_real.read()
                if len(contenido) > _MAX_HOJA_REAL_BYTES:
                    raise HTTPException(status_code=413, detail="El archivo Excel supera el tamaño permitido.")
                if contenido:
                    fd, tmp_name = tempfile.mkstemp(prefix="hoja_real_", suffix=".xlsx")
                    os.close(fd)
                    ruta_tmp_real = Path(tmp_name)
                    ruta_tmp_real.write_bytes(contenido)
                    nom_real_subido = nom_real
        else:
            try:
                raw_json = await request.json()
            except Exception:
                raise HTTPException(status_code=400, detail="No se pudieron leer los datos enviados.")
            if not isinstance(raw_json, dict):
                raise HTTPException(status_code=400, detail="Los datos enviados no tienen el formato esperado.")
            payload = ArmarHojaRequest(**raw_json)

        resultado = await run_in_threadpool(
            armar_hoja_cliente,
            payload.cliente,
            payload.dia,
            payload.chat,
            ruta_tmp_real,
        )
        if nom_real_subido and resultado.get("comparacion_real"):
            resultado["comparacion_real"]["archivo_real"] = nom_real_subido
        return resultado
    except HTTPException:
        raise
    except ValidationError:
        raise HTTPException(status_code=400, detail="Revisa el cliente y el día elegidos antes de continuar.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except (FileNotFoundError, RuntimeError):
        raise HTTPException(
            status_code=500,
            detail="No encontré los archivos necesarios para armar esta hoja.",
        )
    finally:
        if ruta_tmp_real is not None:
            try:
                ruta_tmp_real.unlink(missing_ok=True)
            except OSError:
                pass


@router.get("/descargar")
def api_descargar_excel(
    archivo: str = Query(..., min_length=5, description="Nombre del archivo Excel armado"),
) -> FileResponse:
    """Descarga una hoja Excel armada en `RONALD/_pruebas/`."""
    nombre_limpio = Path(archivo).name
    if nombre_limpio != archivo or ".." in archivo or "/" in archivo or "\\" in archivo:
        raise HTTPException(status_code=400, detail="Ese nombre de archivo no está permitido.")
    if not nombre_limpio.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Solo se pueden descargar archivos Excel (.xlsx).")

    pruebas_dir = (obtener_dir_ronald() / "_pruebas").resolve()
    ruta = (pruebas_dir / nombre_limpio).resolve()
    if ruta == pruebas_dir or not ruta.is_relative_to(pruebas_dir):
        raise HTTPException(status_code=403, detail="No tienes permiso para abrir ese archivo.")
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail="No encontré esa hoja de Excel para descargar.")

    return FileResponse(
        path=str(ruta),
        filename=ruta.name,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

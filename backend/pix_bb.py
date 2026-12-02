# -*- coding: utf-8 -*-
"""Módulo de Conferencia (App 3): Anotar Pix (Bass), Extracto Banco do Brasil,
Abiertos y Lector Genérico de CSV bancario.

Reglas de diseño:
- Reusa los scripts probados de RONALD/_analisis/ (etiqueta_desde_grupos.py,
  abiertos.py y cruce_cliente.py) sin reescribir sus reglas.
- Solo lee, propone, cruza y muestra: nunca envía mensajes, paga ni entra a bancos.
- Raíz del proyecto: variable de entorno BRASILBANCO_RAIZ o carpeta padre de backend/.
"""

from __future__ import annotations

import ast
import csv
import datetime
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import openpyxl
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/pix", tags=["Pix, BB y Abiertos"])


class DiaNoEncontradoError(Exception):
    """Se lanza cuando no existe archivo Bass para el día/fecha solicitado."""


# =============================================================================
# Resolución de rutas, cachés compartidos y carga perezosa de RONALD/_analisis/
# =============================================================================

_MOD_CACHE: Dict[str, Any] = {}
_CTX_BASE_CACHE: Dict[str, Dict[str, Any]] = {}
_CTX_ZIPS_CACHE: Dict[str, Tuple[List[Dict[str, Any]], Dict[str, Any]]] = {}
_CTX_ABIERTOS_CACHE: Dict[str, Dict[str, Any]] = {}
_ULTIMOS_EXT_BB: List[Dict[str, Any]] = []
_MAX_HISTORIAL_EXT_BB = 20


def obtener_raiz_proyecto() -> Path:
    """Devuelve la raíz del proyecto (donde vive RONALD/)."""
    env_raiz = os.getenv("BRASILBANCO_RAIZ")
    if env_raiz:
        return Path(env_raiz).resolve()
    return Path(__file__).resolve().parent.parent


def obtener_ronald_dir() -> Path:
    return obtener_raiz_proyecto() / "RONALD"


def obtener_analisis_dir() -> Path:
    return obtener_ronald_dir() / "_analisis"


def limpiar_caches() -> None:
    """Limpia cachés en memoria (útil si cambian archivos o en pruebas)."""
    _CTX_BASE_CACHE.clear()
    _CTX_ZIPS_CACHE.clear()
    _CTX_ABIERTOS_CACHE.clear()
    _ULTIMOS_EXT_BB.clear()


def _cargar_modulo_analisis(nombre_archivo: str) -> Any:
    """Importa un script de RONALD/_analisis/ sin modificar sys.path."""
    ruta = (obtener_analisis_dir() / nombre_archivo).resolve()
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encontró el script requerido: {ruta}")

    clave = str(ruta)
    if clave in _MOD_CACHE:
        return _MOD_CACHE[clave]

    mod_name = f"_ronald_analisis_{ruta.stem}"
    spec = importlib.util.spec_from_file_location(mod_name, str(ruta))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar el módulo: {ruta}")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    _MOD_CACHE[clave] = modulo
    return modulo


def _get_etg() -> Any:
    return _cargar_modulo_analisis("etiqueta_desde_grupos.py")


def _get_abiertos_mod() -> Any:
    return _cargar_modulo_analisis("abiertos.py")


# =============================================================================
# Utilidades comunes (fechas dinámicas, horas, textos, contexto compartido)
# =============================================================================


def _norm_ascii_lower(texto: Any) -> str:
    if texto is None:
        return ""
    s = unicodedata.normalize("NFKD", str(texto))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def _parse_dia_param(
    valor: Optional[str],
    mes_ref: Optional[int] = None,
    anio_ref: Optional[int] = None,
) -> Tuple[Optional[int], Optional[datetime.date], bool]:
    """Parsea día o fecha sin hardcodear mes ni año.

    Devuelve `(dia_int, fecha_date_o_None, tiene_mes_explicito)`:
    - `'2026-12-05'` / `'05/12/2026'` / `'05.12.2026'` -> `(5, date(2026, 12, 5), True)`
    - `'05-12'` / `'05/12'` -> usa `anio_ref` o el año actual (`today().year`), `tiene_mes_explicito=True`
    - `'28'` -> `(28, date(anio_ref, mes_ref, 28) si ambos se pasaron si no None, False)`
    """
    if valor is None:
        return None, None, False
    s = str(valor).strip()
    if not s:
        return None, None, False

    if re.fullmatch(r"\d{1,2}", s):
        d = int(s)
        if 1 <= d <= 31:
            if mes_ref is not None and anio_ref is not None:
                try:
                    return d, datetime.date(anio_ref, mes_ref, d), False
                except ValueError:
                    return d, None, False
            return d, None, False
        return None, None, False

    m_iso = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m_iso:
        y, mo, dd = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
        try:
            f = datetime.date(y, mo, dd)
            return f.day, f, True
        except ValueError:
            return None, None, False

    m_dm = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})(?:[/\-.](\d{2,4}))?", s)
    if m_dm:
        dd, mo = int(m_dm.group(1)), int(m_dm.group(2))
        if m_dm.group(3):
            yy = int(m_dm.group(3))
            if yy < 100:
                yy += 2000
        else:
            yy = anio_ref if anio_ref is not None else datetime.date.today().year
        try:
            f = datetime.date(yy, mo, dd)
            return f.day, f, True
        except ValueError:
            return None, None, False

    return None, None, False


def _parse_hora_hhmmss(hora_str: Optional[str]) -> Optional[Tuple[int, int, int]]:
    """Convierte '14:30' o '14:30:15' a tupla (hh, mm, ss)."""
    if not hora_str:
        return None
    m = re.search(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", str(hora_str).strip())
    if not m:
        return None
    hh, mm, ss = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)
    if 0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59:
        return hh, mm, ss
    return None


def _parse_hora_minutos(hora_str: Optional[str]) -> Optional[int]:
    """Convierte '14:30' o '14:30:15' a minutos desde las 00:00."""
    hms = _parse_hora_hhmmss(hora_str)
    if hms is None:
        return None
    return hms[0] * 60 + hms[1]


def _fmt_fecha(dt: Any) -> Optional[str]:
    if dt is None:
        return None
    if isinstance(dt, datetime.datetime):
        return dt.strftime("%Y-%m-%d")
    if isinstance(dt, datetime.date):
        return dt.strftime("%Y-%m-%d")
    return str(dt)


def _fmt_hora(dt: Any) -> Optional[str]:
    if isinstance(dt, datetime.datetime):
        if dt.hour == 0 and dt.minute == 0 and dt.second == 0:
            return None
        return dt.strftime("%H:%M")
    return None


def _estado_cobro_etiqueta(etiqueta: str) -> str:
    ab_mod = _get_abiertos_mod()
    cls = ab_mod.es_etiqueta_cliente(etiqueta)
    return {
        "cliente": "COBRADO",
        "verif": "VERIF",
        "interna": "INTERNO",
        "vacia": "ABIERTO",
    }.get(cls, "ABIERTO")


def _cargar_contexto_bass(incluir_zips: bool = True) -> Dict[str, Any]:
    """Carga y cachea Bass y chats .txt una sola vez; los adjuntos .zip se cachean aparte."""
    ronald_dir = str(obtener_ronald_dir().resolve())
    etg = _get_etg()

    base = _CTX_BASE_CACHE.get(ronald_dir)
    if base is None:
        registros, stats_bass = etg.cargar_bass_noviembre(ronald_dir)
        for idx, r in enumerate(registros):
            r["_idx"] = idx

        eventos_txt, cobertura_chat, obtener_tasa = etg.cargar_chats_txt(ronald_dir)
        ev_txt_por_dia: Dict[Tuple[int, int], List[Dict[str, Any]]] = defaultdict(list)
        for ev in eventos_txt:
            d_ev = ev["dt_bra_est"]
            ev_txt_por_dia[(d_ev.month, d_ev.day)].append(ev)

        dias_disp = stats_bass.get("dias_disponibles", [])
        historiales_causales = etg.construir_historial_causal(registros, dias_disp)

        hist_completo: Dict[str, Counter] = defaultdict(Counter)
        for r in registros:
            if r.get("etiqueta_gen"):
                hist_completo[r["pagador_norm"]][r["etiqueta_gen"]] += 1

        # Inferir fechas disponibles reales (día, mes, año, archivo) sin hardcodear mes/año
        fechas_info: Dict[Tuple[int, int, int], str] = {}
        por_dia_arch: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        for r in registros:
            por_dia_arch[r["dia_archivo"]].append(r)

        for d_arch in sorted(por_dia_arch):
            regs_d = por_dia_arch[d_arch]
            dts_validos = [r["dt"] for r in regs_d if isinstance(r.get("dt"), datetime.datetime)]
            if dts_validos:
                (anio_p, mes_p) = Counter((dt.year, dt.month) for dt in dts_validos).most_common(1)[0][0]
            else:
                hoy = datetime.date.today()
                anio_p, mes_p = hoy.year, hoy.month
            arch_p = Counter(r["archivo"] for r in regs_d).most_common(1)[0][0]
            fechas_info[(anio_p, mes_p, d_arch)] = arch_p

        fechas_disponibles = [
            {
                "dia": d,
                "mes": mo,
                "anio": yy,
                "valor": f"{yy:04d}-{mo:02d}-{d:02d}",
                "etiqueta": f"{d:02d}/{mo:02d}/{yy:04d}",
                "archivo": arch,
            }
            for (yy, mo, d), arch in sorted(fechas_info.items())
        ]

        base = {
            "ronald_dir": ronald_dir,
            "registros": registros,
            "stats_bass": stats_bass,
            "fechas_disponibles": fechas_disponibles,
            "cobertura_chat": cobertura_chat,
            "eventos_txt": eventos_txt,
            "ev_txt_por_dia": ev_txt_por_dia,
            "historiales_causales": historiales_causales,
            "hist_completo": hist_completo,
            "obtener_tasa": obtener_tasa,
        }
        _CTX_BASE_CACHE[ronald_dir] = base

    if not incluir_zips:
        return {
            **base,
            "stats_zip": {"zips_encontrados": 0, "pix_extraidos": 0, "omitido": True},
            "ev_por_dia": base["ev_txt_por_dia"],
        }

    zips_cached = _CTX_ZIPS_CACHE.get(ronald_dir)
    if zips_cached is None:
        eventos_zip, stats_zip = etg.cargar_adjuntos_zip(ronald_dir)
        zips_cached = (eventos_zip, stats_zip)
        _CTX_ZIPS_CACHE[ronald_dir] = zips_cached

    eventos_zip, stats_zip = zips_cached
    ev_todos_por_dia: Dict[Tuple[int, int], List[Dict[str, Any]]] = defaultdict(list)
    for k, lst in base["ev_txt_por_dia"].items():
        ev_todos_por_dia[k].extend(lst)
    for ev in eventos_zip:
        d_ev = ev["dt_bra_est"]
        ev_todos_por_dia[(d_ev.month, d_ev.day)].append(ev)

    return {
        **base,
        "stats_zip": stats_zip,
        "ev_por_dia": ev_todos_por_dia,
    }


def _cargar_contexto_abiertos() -> Dict[str, Any]:
    """Carga y cachea abiertos de Pix, abiertos BB, extracto BB y todos los Bass vía abiertos.py."""
    ronald_dir = str(obtener_ronald_dir().resolve())
    if ronald_dir in _CTX_ABIERTOS_CACHE:
        return _CTX_ABIERTOS_CACHE[ronald_dir]

    ab_mod = _get_abiertos_mod()
    drive_dir = obtener_ronald_dir() / "_drive_noviembre"
    ab_mod.DRIVE_DIR = str(drive_dir)

    abiertos_pix: List[Dict[str, Any]] = []
    sin_parsear: List[Any] = []
    if (drive_dir / "abiertos noviembre.xlsx").is_file():
        abiertos_pix, sin_parsear = ab_mod.cargar_abiertos_pix()

    bass_all: List[Dict[str, Any]] = []
    if drive_dir.is_dir():
        bass_all = ab_mod.cargar_bass_todos()

    ab_bb: List[Dict[str, Any]] = []
    if (drive_dir / "abierto banco de brasil noviembre.xlsx").is_file():
        ab_bb = ab_mod.cargar_bb("abierto banco de brasil noviembre.xlsx")

    bb_all: List[Dict[str, Any]] = []
    if (drive_dir / "banco de brasil noviembre.xlsx").is_file():
        bb_all = ab_mod.cargar_bb("banco de brasil noviembre.xlsx")

    ctx = {
        "abiertos_pix": abiertos_pix,
        "sin_parsear": sin_parsear,
        "bass_all": bass_all,
        "ab_bb": ab_bb,
        "bb_all": bb_all,
    }
    _CTX_ABIERTOS_CACHE[ronald_dir] = ctx
    return ctx


def _evaluar_propuesta_pix(
    pix: Dict[str, Any],
    ev_por_dia: Dict[Tuple[int, int], List[Dict[str, Any]]],
    historiales: Dict[int, Dict[str, Counter]],
    ventana_min: int = 300,
    cands_chat_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Propone cliente para un Pix reusando etiqueta_desde_grupos.py y calcula nivel de seguridad."""
    etg = _get_etg()
    dia_key = pix.get("dia_archivo", 99)
    hist_dia = historiales.get(dia_key, {})
    pag_norm = pix.get("pagador_norm", "")
    cnt_pag: Counter = hist_dia.get(pag_norm, Counter())

    if cands_chat_override is not None:
        cands_chat = cands_chat_override
    else:
        cands_chat = (
            etg.buscar_candidatos_chat(pix, ev_por_dia, ventana_min=ventana_min)
            if pix.get("dt") is not None
            else {}
        )
    pred = etg.predecir_combinado(pix, cands_chat, historiales)

    candidatos_ui: List[Dict[str, Any]] = []
    vistos_cli = set()

    for cli, info in sorted(cands_chat.items(), key=lambda kv: kv[1]["score"]):
        vistos_cli.add(cli)
        origen_txt = {
            "pdf": "comprobante PDF del grupo",
            "ocr": "foto del comprobante en el grupo",
            "txt_rs": "monto en reales escrito en el grupo",
            "txt_bs": "monto en bolivianos en el grupo",
        }.get(info["tipo"], "mensaje en el grupo")
        candidatos_ui.append({
            "cliente": cli,
            "origen": origen_txt,
            "exacto": bool(info["es_exacto"]),
            "coincide_nombre": bool(info["hint_match"]),
            "diferencia_min": int(info["diff_min"]),
            "pagos_previos": int(cnt_pag.get(cli, 0)),
        })

    for cli, veces in cnt_pag.most_common(4):
        if cli in vistos_cli:
            continue
        vistos_cli.add(cli)
        candidatos_ui.append({
            "cliente": cli,
            "origen": f"historial del pagador ({veces} pago(s) previos)",
            "exacto": False,
            "coincide_nombre": True,
            "diferencia_min": None,
            "pagos_previos": int(veces),
        })

    if pred is None:
        return {
            "cliente_propuesto": None,
            "seguridad": "SIN_PROPUESTA",
            "es_dudoso": True,
            "motivo": "Pagador nuevo sin comprobante ni monto coincidente en los grupos.",
            "candidatos": candidatos_ui,
        }

    total_hist = sum(cnt_pag.values())
    veces_pred = int(cnt_pag.get(pred, 0))
    ratio_hist = (veces_pred / total_hist) if total_hist else 0.0
    cand_pred = cands_chat.get(pred)
    exactos = {k: v for k, v in cands_chat.items() if v["es_exacto"]}

    if cand_pred and cand_pred["es_exacto"]:
        tipo_desc = {
            "pdf": "comprobante PDF",
            "ocr": "foto del comprobante",
            "txt_rs": "monto exacto en reales",
        }.get(cand_pred["tipo"], "comprobante")
        diff_m = int(cand_pred["diff_min"])
        if len(exactos) == 1 or cand_pred["hint_match"] or veces_pred >= 1:
            seguridad = "ALTA"
            extra_hist = f" y confirmado por historial ({veces_pred} previos)" if veces_pred >= 1 else ""
            motivo = f"Coincide con {tipo_desc} en el grupo de {pred} (±{diff_m} min){extra_hist}."
        else:
            seguridad = "MEDIA"
            motivo = f"Hay {len(exactos)} grupos con el mismo monto; {pred} es el más cercano (±{diff_m} min)."
    elif cand_pred and not cand_pred["es_exacto"]:
        diff_m = int(cand_pred["diff_min"])
        if veces_pred >= 2 and ratio_hist >= 0.8:
            seguridad = "ALTA"
            motivo = f"Coincide con pedido en Bs en {pred} (±{diff_m} min) y el pagador es habitual ({veces_pred}/{total_hist})."
        elif veces_pred >= 1 or len(cands_chat) == 1:
            seguridad = "MEDIA"
            extra = f" + {veces_pred} pago(s) previos" if veces_pred else ""
            motivo = f"Coincide con monto en Bs en el grupo de {pred} (±{diff_m} min){extra}."
        else:
            seguridad = "BAJA"
            motivo = f"Varios grupos pidieron un monto parecido en Bs; revisar si corresponde a {pred}."
    else:
        if veces_pred >= 2 and ratio_hist >= 0.85:
            seguridad = "ALTA"
            motivo = f"Pagador habitual de {pred} ({veces_pred} de {total_hist} pagos previos)."
        elif veces_pred >= 1 and ratio_hist >= 0.6:
            seguridad = "MEDIA"
            motivo = f"Este pagador ya envió antes a {pred} ({veces_pred} de {total_hist} pagos previos)."
        else:
            seguridad = "BAJA"
            motivo = f"Pagador compartido entre varios clientes ({veces_pred} de {total_hist} para {pred}); revisar."

    es_dudoso = seguridad in ("BAJA", "SIN_PROPUESTA") or (
        seguridad == "MEDIA" and len(exactos) > 1
    )

    return {
        "cliente_propuesto": pred,
        "seguridad": seguridad,
        "es_dudoso": es_dudoso,
        "motivo": motivo,
        "candidatos": candidatos_ui[:5],
    }


def _resumen_items_propuestos(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    seg_cnt = Counter(it.get("seguridad", "SIN_PROPUESTA") for it in items)
    est_cnt = Counter(it.get("estado_cobro", "ABIERTO") for it in items)
    conf_cnt = Counter(it.get("estado_conferencia", "OK") for it in items)
    total_rs = round(
        sum(float(it.get("monto") or 0.0) for it in items if it.get("cuenta_en_total", True)),
        2,
    )
    excluidos_rs = round(
        sum(float(it.get("monto") or 0.0) for it in items if not it.get("cuenta_en_total", True)),
        2,
    )
    return {
        "total": len(items),
        "validos": sum(1 for it in items if it.get("cuenta_en_total", True)),
        "total_reales": total_rs,
        "total_excluidos_reales": excluidos_rs,
        "no_entro": conf_cnt.get("NO ENTRÓ", 0),
        "duplicados": conf_cnt.get("DUPLICADO", 0),
        "por_confirmar": conf_cnt.get("POR CONFIRMAR", 0),
        "con_propuesta": sum(1 for it in items if it.get("cliente_propuesto")),
        "seguridad_alta": seg_cnt.get("ALTA", 0),
        "seguridad_media": seg_cnt.get("MEDIA", 0),
        "seguridad_baja": seg_cnt.get("BAJA", 0),
        "sin_propuesta": seg_cnt.get("SIN_PROPUESTA", 0),
        "dudosos": sum(1 for it in items if it.get("es_dudoso")),
        "ya_etiquetados": est_cnt.get("COBRADO", 0),
        "en_verif": est_cnt.get("VERIF", 0),
        "internos": est_cnt.get("INTERNO", 0),
        "sin_etiqueta": est_cnt.get("ABIERTO", 0),
    }


# =============================================================================
# Marcas de Conferencia (Romer y Nicol): «x» = NO ENTRÓ, «2» = DUPLICADO
# =============================================================================

_CONF_RE_X_EXACT = re.compile(r"^\s*(?:\(\s*x\s*\)|x)\s*$", re.I)
_CONF_RE_X_INI = re.compile(r"^\s*(?:\(\s*x\s*\)|x)(?:\s*[\t|:\-]\s*|\s+)", re.I)
_CONF_RE_X_FIN = re.compile(r"(?:\s*[\t|:\-]\s*|\s+)(?:\(\s*x\s*\)|x)\s*$", re.I)

_CONF_RE_2_EXACT = re.compile(r"^\s*2\s*$")
_CONF_RE_2_PAREN_INI = re.compile(r"^\s*\(\s*2\s*\)(?:\s*[\t|:\-]\s*|\s+)")
_CONF_RE_2_DELIM_INI = re.compile(r"^\s*2(?:\s*[\t|:]\s*|\s+-\s+)")
_CONF_RE_2_ESP_INI = re.compile(r"^\s*2\s+(?=\S)")

_CONF_RE_2_PAREN_FIN = re.compile(r"(?:\s*[\t|:\-]\s*|\s+)\(\s*2\s*\)\s*$")
_CONF_RE_2_DELIM_FIN = re.compile(r"(?:\s*[\t|:]\s*|\s+-\s+)2\s*$")
_CONF_RE_2_ESP_FIN = re.compile(r"\s+2\s*$")


def _extraer_monto_linea_conferencia(texto: str) -> Optional[float]:
    """Extrae un monto positivo de una línea de lista de Conferencia (ignorando fechas, horas y documentos)."""
    if not texto:
        return None
    s = texto.strip()
    if not s:
        return None

    # Quitar fechas, horas, CPF/CNPJ y números de documento largos para no confundirlos con montos
    sin_meta = re.sub(r"\b\d{4}-\d{1,2}-\d{1,2}\b", " ", s)
    sin_meta = re.sub(r"\b\d{1,2}[/\-]\d{1,2}(?:[/\-]\d{2,4})?\b", " ", sin_meta)
    sin_meta = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b", " ", sin_meta)
    sin_meta = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", sin_meta)
    sin_meta = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", " ", sin_meta)
    sin_meta = re.sub(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b", " ", sin_meta)
    sin_meta = re.sub(r"\b\d{7,}\b", " ", sin_meta)

    etg = _get_etg()
    patrones = (
        r"(?i)R\$\s*(-?\s*\d[\d.,]*)",
        r"(?i)(-?\s*\d[\d.,]*)\s*BRL\b",
        r"(-?\d{1,3}(?:\.\d{3})*,\d{2})",
        r"(-?\d+,\d{1,2})",
        r"(-?\d+\.\d{2})\b",
        r"(-?\d{1,3}(?:\.\d{3})+)\b",
        r"(-?\d+)\b",
    )
    for pat in patrones:
        m = re.search(pat, sin_meta)
        if not m:
            continue
        tok = m.group(1).replace(" ", "")
        mv = etg.parse_num_flexible(tok)
        if mv is not None and mv > 0:
            return round(float(mv), 2)
    return None


def detectar_marca_conferencia(linea: str) -> Dict[str, Any]:
    """Detecta las marcas de Conferencia (Romer/Nicol) en una línea de pago:
    - «x» / «X» separada del monto al inicio o al final -> NO ENTRÓ (no suma)
    - «2» separada del monto al inicio o al final -> DUPLICADO (no suma)
    - Ambigüedad sobre si «2» es marca o parte del monto (o marcas contradictorias) -> POR CONFIRMAR (no suma)
    - Un «2» que es parte del monto (ej. «R$ 200,00», «2.500,00», «R$ 2») -> OK (sí suma)
    """
    orig = (linea or "").strip()
    if not orig:
        return {
            "estado_conferencia": "OK",
            "cuenta_en_total": True,
            "marca_detectada": None,
            "linea_limpia": "",
            "motivo_marca": "",
        }

    # 1. Detectar marca «x» / «X» al inicio o al final
    tiene_x = False
    limpia = orig
    if _CONF_RE_X_EXACT.match(limpia):
        return {
            "estado_conferencia": "NO ENTRÓ",
            "cuenta_en_total": False,
            "marca_detectada": "x",
            "linea_limpia": "",
            "motivo_marca": "Marcado con «x» (NO ENTRÓ a la cuenta; no se suma).",
        }
    if _CONF_RE_X_INI.match(limpia):
        tiene_x = True
        limpia = _CONF_RE_X_INI.sub("", limpia, count=1).strip()
    if _CONF_RE_X_FIN.search(limpia):
        tiene_x = True
        limpia = _CONF_RE_X_FIN.sub("", limpia, count=1).strip()

    # 2. Detectar marca «2» separada al inicio o al final (o ambigüedad)
    tiene_2 = False
    es_ambigua = False
    motivo_ambigua = ""

    if _CONF_RE_2_EXACT.match(limpia):
        es_ambigua = True
        motivo_ambigua = "Solo figura «2» sin otro monto claro: confirmar si es marca de duplicado o monto."
    else:
        # 2a. «2» al inicio con delimitador explícito: (2), 2\t, 2 -, 2:, 2|
        m_ini_ex = _CONF_RE_2_PAREN_INI.match(limpia) or _CONF_RE_2_DELIM_INI.match(limpia)
        if m_ini_ex:
            resto = limpia[m_ini_ex.end():].strip()
            if re.fullmatch(r"2", resto):
                es_ambigua = True
                motivo_ambigua = "Aparece «2» repetido sin monto claro: confirmar si es marca o monto."
            elif _extraer_monto_linea_conferencia(resto) is not None:
                tiene_2 = True
                limpia = resto
            else:
                es_ambigua = True
                motivo_ambigua = "Marca «2» al inicio sin un monto claro al lado: confirmar."
        elif _CONF_RE_2_ESP_INI.match(limpia):
            resto = _CONF_RE_2_ESP_INI.sub("", limpia, count=1).strip()
            # «2 500», «2 000», «2 50» o «2 2» sin R$ ni decimales es ambiguo (puede ser 2.500 / 2,50 / duplicado)
            if re.fullmatch(r"\d{2,3}", resto) or re.fullmatch(r"2", resto):
                es_ambigua = True
                motivo_ambigua = f"Ambiguo («{orig}»): no está claro si «2» es marca de duplicado o parte del monto."
            elif _extraer_monto_linea_conferencia(resto) is not None:
                tiene_2 = True
                limpia = resto
            else:
                es_ambigua = True
                motivo_ambigua = f"Ambiguo («{orig}»): «2» al inicio sin otro monto identificable."

        # 2b. «2» al final con delimitador explícito o espacio (si aún no se resolvió)
        if not es_ambigua and not tiene_2:
            m_fin_ex = _CONF_RE_2_PAREN_FIN.search(limpia) or _CONF_RE_2_DELIM_FIN.search(limpia)
            if m_fin_ex:
                antes = limpia[:m_fin_ex.start()].strip()
                if re.fullmatch(r"2", antes):
                    es_ambigua = True
                    motivo_ambigua = "Aparece «2» repetido sin monto claro: confirmar si es marca o monto."
                elif _extraer_monto_linea_conferencia(antes) is not None:
                    tiene_2 = True
                    limpia = antes
                else:
                    es_ambigua = True
                    motivo_ambigua = "Marca «2» al final sin un monto claro: confirmar."
            elif _CONF_RE_2_ESP_FIN.search(limpia):
                antes = _CONF_RE_2_ESP_FIN.sub("", limpia, count=1).strip()
                # «R$ 2» o «BRL 2»: el 2 ES el monto explícito, no marca
                if re.search(r"(?i)(?:R\$|BRL)\s*$", antes):
                    pass
                elif re.fullmatch(r"2", antes):
                    es_ambigua = True
                    motivo_ambigua = "Aparece «2 2»: confirmar si es marca de duplicado o monto."
                elif _extraer_monto_linea_conferencia(antes) is not None:
                    tiene_2 = True
                    limpia = antes
                else:
                    es_ambigua = True
                    motivo_ambigua = f"Ambiguo («{orig}»): «2» al final sin otro monto claro; confirmar si es duplicado o R$ 2."

    # Contradicción: marca «x» y marca «2» en la misma línea
    if tiene_x and (tiene_2 or es_ambigua):
        return {
            "estado_conferencia": "POR CONFIRMAR",
            "cuenta_en_total": False,
            "marca_detectada": "ambigua",
            "linea_limpia": limpia,
            "motivo_marca": "La línea tiene marca «x» y «2» a la vez: confirmar antes de sumar.",
        }

    if es_ambigua:
        return {
            "estado_conferencia": "POR CONFIRMAR",
            "cuenta_en_total": False,
            "marca_detectada": "ambigua",
            "linea_limpia": limpia,
            "motivo_marca": motivo_ambigua or "No se puede asegurar si «2» es marca o monto; no se suma.",
        }

    if tiene_x:
        return {
            "estado_conferencia": "NO ENTRÓ",
            "cuenta_en_total": False,
            "marca_detectada": "x",
            "linea_limpia": limpia,
            "motivo_marca": "Marcado con «x» (NO ENTRÓ a la cuenta; no se suma).",
        }

    if tiene_2:
        return {
            "estado_conferencia": "DUPLICADO",
            "cuenta_en_total": False,
            "marca_detectada": "2",
            "linea_limpia": limpia,
            "motivo_marca": "Marcado con «2» (DUPLICADO; no se suma).",
        }

    return {
        "estado_conferencia": "OK",
        "cuenta_en_total": True,
        "marca_detectada": None,
        "linea_limpia": orig,
        "motivo_marca": "",
    }


def _detectar_marca_etiqueta_bass(etiqueta: str) -> Dict[str, Any]:
    """Detecta marcas explícitas de Conferencia («x» / «2») en la celda de etiqueta de un Bass sin confundir clientes."""
    s = (etiqueta or "").strip()
    if not s:
        return {"estado_conferencia": "OK", "cuenta_en_total": True, "marca_detectada": None, "motivo_marca": ""}
    if _CONF_RE_X_EXACT.match(s) or _CONF_RE_X_INI.match(s) or _CONF_RE_X_FIN.search(s):
        return {
            "estado_conferencia": "NO ENTRÓ",
            "cuenta_en_total": False,
            "marca_detectada": "x",
            "motivo_marca": "Etiqueta marcada con «x» (NO ENTRÓ; no se suma).",
        }
    if re.fullmatch(r"\(?\s*2\s*\)?", s) or re.match(r"^\(\s*2\s*\)\s+", s) or re.search(r"\s+\(\s*2\s*\)$", s):
        return {
            "estado_conferencia": "DUPLICADO",
            "cuenta_en_total": False,
            "marca_detectada": "2",
            "motivo_marca": "Etiqueta marcada con «2» (DUPLICADO; no se suma).",
        }
    return {"estado_conferencia": "OK", "cuenta_en_total": True, "marca_detectada": None, "motivo_marca": ""}


def leer_lista_conferencia(
    texto: str,
    fecha_defecto: Optional[str] = None,
    proponer_clientes: bool = True,
    incluir_zips: bool = False,
) -> Dict[str, Any]:
    """Lee una lista de pagos escrita/pegada por Conferencia (Romer y Nicol).
    Detecta marcas «x» (NO ENTRÓ), «2» (DUPLICADO) y casos ambiguos (POR CONFIRMAR).
    Solo suma al total las líneas con estado «OK»."""
    etg = _get_etg()
    ctx_bass = _cargar_contexto_bass(incluir_zips=incluir_zips) if proponer_clientes else None
    _, fecha_def_obj, _ = _parse_dia_param(fecha_defecto)

    items: List[Dict[str, Any]] = []
    lineas_sin_monto = 0

    for idx_lin, linea_raw in enumerate(texto.splitlines(), 1):
        orig = linea_raw.strip()
        if not orig:
            continue

        marca = detectar_marca_conferencia(orig)
        estado_conf = marca["estado_conferencia"]
        cuenta_en_total = bool(marca["cuenta_en_total"])
        limpia = marca["linea_limpia"]

        # Extraer fecha, hora, monto y pagador aproximado de la línea limpia
        dt_val: Optional[datetime.datetime] = None
        hora_str: Optional[str] = None
        m_f = re.search(r"(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[/\-]\d{1,2}(?:[/\-]\d{2,4})?|\d{1,2}\.\d{1,2}\.\d{2,4})", limpia)
        m_h = re.search(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b", limpia)
        if m_h:
            hora_str = m_h.group(1)
        if m_f:
            dt_val, h_p = _parse_fecha_y_hora_csv(m_f.group(1), hora_str or "")
            if dt_val is None:
                _, f_dm, _ = _parse_dia_param(m_f.group(1))
                if f_dm is not None:
                    dt_val = datetime.datetime(f_dm.year, f_dm.month, f_dm.day)
                    hms = _parse_hora_hhmmss(hora_str)
                    if hms:
                        dt_val = dt_val.replace(hour=hms[0], minute=hms[1], second=hms[2])
            if h_p and not hora_str:
                hora_str = h_p
        elif fecha_def_obj is not None:
            dt_val = datetime.datetime(fecha_def_obj.year, fecha_def_obj.month, fecha_def_obj.day)
            hms = _parse_hora_hhmmss(hora_str)
            if hms:
                dt_val = dt_val.replace(hour=hms[0], minute=hms[1], second=hms[2])

        monto = None if estado_conf == "POR CONFIRMAR" else _extraer_monto_linea_conferencia(limpia)
        if estado_conf == "OK" and monto is None:
            lineas_sin_monto += 1
            continue

        # Extraer nombre de pagador quitando fechas, horas, montos y símbolos monetarios
        pag_txt = re.sub(r"\b\d{4}-\d{1,2}-\d{1,2}\b", " ", limpia)
        pag_txt = re.sub(r"\b\d{1,2}[/\-]\d{1,2}(?:[/\-]\d{2,4})?\b", " ", pag_txt)
        pag_txt = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b", " ", pag_txt)
        pag_txt = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", pag_txt)
        pag_txt = re.sub(r"(?i)R\$\s*[\d.,]+|[\d.,]+\s*BRL\b|\(\s*[+-]\s*\)", " ", pag_txt)
        pag_txt = re.sub(r"\b\d[\d.,]*\b", " ", pag_txt)
        pag_txt = re.sub(r"[\t|:\-]+", " ", pag_txt)
        pag_txt = re.sub(r"\s+", " ", pag_txt).strip()

        prop = {
            "cliente_propuesto": None,
            "seguridad": "SIN_PROPUESTA",
            "es_dudoso": estado_conf != "OK",
            "motivo": marca["motivo_marca"] or "Sin nombre de pagador para proponer cliente.",
            "candidatos": [],
        }
        if ctx_bass is not None and monto is not None and pag_txt and not etg.es_pagador_excluido(pag_txt):
            pix_sim = {
                "dia_archivo": 99,
                "pagador_norm": etg.norm_texto(pag_txt),
                "dt": dt_val,
                "monto": monto,
            }
            prop = _evaluar_propuesta_pix(pix_sim, ctx_bass["ev_por_dia"], {99: ctx_bass["hist_completo"]})
            if marca["motivo_marca"]:
                prop["motivo"] = f"{marca['motivo_marca']} ({prop['motivo']})"
            if not cuenta_en_total:
                prop["es_dudoso"] = True

        estado_cobro_map = {
            "NO ENTRÓ": "NO_ENTRO",
            "DUPLICADO": "DUPLICADO",
            "POR CONFIRMAR": "POR_CONFIRMAR",
            "OK": "ABIERTO",
        }
        items.append({
            "fila": idx_lin,
            "linea_original": orig,
            "fecha": _fmt_fecha(dt_val),
            "hora": hora_str,
            "pagador": pag_txt,
            "monto": monto,
            "estado_conferencia": estado_conf,
            "cuenta_en_total": cuenta_en_total,
            "marca_detectada": marca["marca_detectada"],
            "motivo_marca": marca["motivo_marca"],
            "estado_cobro": estado_cobro_map[estado_conf],
            "cliente_propuesto": prop["cliente_propuesto"],
            "seguridad": prop["seguridad"],
            "es_dudoso": prop["es_dudoso"],
            "motivo": prop["motivo"],
            "candidatos": prop["candidatos"],
        })

    resumen = _resumen_items_propuestos(items)
    resumen["lineas_sin_monto_ignoradas"] = lineas_sin_monto
    return {
        "resumen": resumen,
        "items": items,
    }


# =============================================================================
# (a) Lector de Bass del día + propuestas de cliente
# =============================================================================


def _parse_fecha_excel_general(val: Any) -> Optional[datetime.datetime]:
    """Parsea una celda de fecha/hora de cualquier mes sin la corrección exclusiva de noviembre."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, datetime.datetime):
        return val
    if isinstance(val, datetime.date):
        return datetime.datetime(val.year, val.month, val.day)
    if isinstance(val, str):
        dt, _ = _parse_fecha_y_hora_csv(val)
        return dt
    return None


def _extraer_dt_celdas_general(celdas: List[Any]) -> Optional[datetime.datetime]:
    for c in celdas:
        dt = _parse_fecha_excel_general(c)
        if dt is not None:
            return dt
    return None


def _leer_bass_otro_mes_bytes(
    contenido: bytes,
    nombre_archivo: str,
    dia_arch: Optional[int],
) -> List[Dict[str, Any]]:
    """Lee un archivo Bass cuyo mes no es noviembre usando solo símbolos públicos de etiqueta_desde_grupos."""
    etg = _get_etg()
    ab_mod = _get_abiertos_mod()
    wb = openpyxl.load_workbook(io.BytesIO(contenido), data_only=True, read_only=True)
    registros: List[Dict[str, Any]] = []
    try:
        for ws in wb.worksheets:
            st = re.sub(r"\s+", " ", ws.title.strip().lower())
            es_tipo_a = st in etg.HOJAS_TIPO_A
            es_tipo_b = (
                st in etg.HOJAS_TIPO_B
                or st.startswith("brito")
                or st.startswith("mt b")
                or st.startswith("arven")
            )
            if not es_tipo_a and not es_tipo_b:
                continue

            for fila_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
                if not row:
                    continue

                if es_tipo_a:
                    # Bloque izquierdo: (pagador, fecha, monto, etiqueta)
                    if len(row) >= 3 and isinstance(row[0], str) and row[0].strip():
                        pag = row[0].strip()
                        dt_val = _parse_fecha_excel_general(row[1])
                        if (
                            dt_val is not None
                            and not etg.es_pagador_excluido(pag)
                            and not isinstance(row[2], (datetime.datetime, datetime.date, datetime.time))
                        ):
                            mv = etg.parse_monto_bass(row[2])
                            if isinstance(mv, (int, float)) and mv > 0:
                                etq = row[3].strip() if len(row) > 3 and isinstance(row[3], str) else ""
                                registros.append({
                                    "archivo": nombre_archivo,
                                    "dia_archivo": dia_arch or dt_val.day,
                                    "pestana": ws.title,
                                    "fila": fila_idx,
                                    "bloque": "izq",
                                    "pagador": pag,
                                    "pagador_norm": etg.norm_texto(pag),
                                    "dt": dt_val,
                                    "monto": round(float(mv), 2),
                                    "etiqueta": etq,
                                    "cliente_8": etg.norm_etiqueta_cliente(etq),
                                    "etiqueta_gen": etg.norm_etiqueta_generica(etq),
                                })

                    # Bloque derecho de arrastre
                    for sc in (5, 6, 7):
                        if len(row) <= sc + 2:
                            continue
                        cel = row[sc]
                        if not isinstance(cel, str) or not cel.strip():
                            continue
                        cel_s = cel.strip()
                        if etg.norm_texto(cel_s) == "entrada":
                            sub_celdas = list(row[sc:])
                            dt_orig = _extraer_dt_celdas_general(sub_celdas)
                            res_f = ab_mod.extraer_registro_flexible(sub_celdas)
                            if res_f is not None:
                                f_f, m_f, pag_f, etq_f = res_f
                                dt_f = dt_orig or _parse_fecha_excel_general(f_f)
                                if dt_f is not None and not etg.es_pagador_excluido(pag_f):
                                    registros.append({
                                        "archivo": nombre_archivo,
                                        "dia_archivo": dia_arch or dt_f.day,
                                        "pestana": ws.title,
                                        "fila": fila_idx,
                                        "bloque": "der",
                                        "pagador": pag_f,
                                        "pagador_norm": etg.norm_texto(pag_f),
                                        "dt": dt_f,
                                        "monto": round(float(m_f), 2),
                                        "etiqueta": etq_f,
                                        "cliente_8": etg.norm_etiqueta_cliente(etq_f),
                                        "etiqueta_gen": etg.norm_etiqueta_generica(etq_f),
                                    })
                            break
                        if etg.es_pagador_excluido(cel_s) or etg.norm_texto(cel_s) in ("saida", "tarifa"):
                            continue
                        dt_r = _parse_fecha_excel_general(row[sc + 1])
                        if dt_r is None or isinstance(row[sc + 2], (datetime.datetime, datetime.date, datetime.time)):
                            continue
                        mv_r = etg.parse_monto_bass(row[sc + 2])
                        if isinstance(mv_r, (int, float)) and mv_r > 0:
                            etq_r = row[sc + 3].strip() if len(row) > sc + 3 and isinstance(row[sc + 3], str) else ""
                            registros.append({
                                "archivo": nombre_archivo,
                                "dia_archivo": dia_arch or dt_r.day,
                                "pestana": ws.title,
                                "fila": fila_idx,
                                "bloque": "der",
                                "pagador": cel_s,
                                "pagador_norm": etg.norm_texto(cel_s),
                                "dt": dt_r,
                                "monto": round(float(mv_r), 2),
                                "etiqueta": etq_r,
                                "cliente_8": etg.norm_etiqueta_cliente(etq_r),
                                "etiqueta_gen": etg.norm_etiqueta_generica(etq_r),
                            })
                        break

                elif es_tipo_b:
                    fila_celdas = list(row)
                    dt_orig = _extraer_dt_celdas_general(fila_celdas)
                    res_f = ab_mod.extraer_registro_flexible(fila_celdas)
                    if res_f is not None:
                        f_f, m_f, pag_f, etq_f = res_f
                        dt_f = dt_orig or _parse_fecha_excel_general(f_f)
                        if dt_f is not None and not etg.es_pagador_excluido(pag_f):
                            registros.append({
                                "archivo": nombre_archivo,
                                "dia_archivo": dia_arch or dt_f.day,
                                "pestana": ws.title,
                                "fila": fila_idx,
                                "bloque": "brito",
                                "pagador": pag_f,
                                "pagador_norm": etg.norm_texto(pag_f),
                                "dt": dt_f,
                                "monto": round(float(m_f), 2),
                                "etiqueta": etq_f,
                                "cliente_8": etg.norm_etiqueta_cliente(etq_f),
                                "etiqueta_gen": etg.norm_etiqueta_generica(etq_f),
                            })
    finally:
        wb.close()

    if dia_arch is None and registros:
        dia_pred = Counter(r["dt"].day for r in registros if r.get("dt")).most_common(1)[0][0]
        for r in registros:
            r["dia_archivo"] = dia_pred

    return registros


def leer_bass_excel_bytes(
    contenido: bytes,
    nombre_archivo: str = "bass_subido.xlsx",
    dia_forzado: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Lee un archivo Excel en formato Bass dd-mm.xlsx.

    - Para archivos de noviembre (`dd-11`), delega directamente en
      `etiqueta_desde_grupos.cargar_bass_noviembre` sin reescribir reglas ni usar privados.
    - Para cualquier otro mes (ej. `dd-12`), lee las mismas pestañas sin invertir fechas de otro mes.
    """
    etg = _get_etg()
    m_dm = re.search(r"(\d{1,2})[-_.](\d{1,2})(?:[-_.](\d{2,4}))?", nombre_archivo)
    dia_arch = dia_forzado
    mes_arch: Optional[int] = None
    if m_dm:
        if dia_arch is None:
            dia_arch = int(m_dm.group(1))
        mes_arch = int(m_dm.group(2))

    # Si es archivo de noviembre, delegar 100 % en etg.cargar_bass_noviembre
    if mes_arch == 11:
        dia_etg = dia_arch if dia_arch is not None else 1
        with tempfile.TemporaryDirectory() as tmpdir:
            drv = Path(tmpdir) / "_drive_noviembre"
            drv.mkdir(parents=True, exist_ok=True)
            destino = drv / f"Bass {dia_etg:02d}-11.xlsx"
            destino.write_bytes(contenido)
            registros, _ = etg.cargar_bass_noviembre(tmpdir)
            for r in registros:
                r["archivo"] = nombre_archivo
                if dia_forzado is not None:
                    r["dia_archivo"] = dia_forzado
            return registros

    return _leer_bass_otro_mes_bytes(contenido, nombre_archivo, dia_arch)


def proponer_clientes_lista_pix(
    registros_dia: List[Dict[str, Any]],
    incluir_zips: bool = True,
    usar_historial_causal: bool = True,
    cuenta: Optional[str] = None,
    solo_dudosos: bool = False,
    solo_sin_etiqueta: bool = False,
) -> Dict[str, Any]:
    """Propone cliente + seguridad para una lista de registros Pix (formato etiqueta_desde_grupos)."""
    ctx = _cargar_contexto_bass(incluir_zips=incluir_zips)
    etg = _get_etg()

    if usar_historial_causal:
        dias_presentes = sorted({r["dia_archivo"] for r in registros_dia})
        historiales = {}
        for d in dias_presentes:
            if d in ctx["historiales_causales"]:
                historiales[d] = ctx["historiales_causales"][d]
            else:
                historiales[d] = ctx["hist_completo"]
    else:
        historiales = {r["dia_archivo"]: ctx["hist_completo"] for r in registros_dia}

    cuenta_norm = _norm_ascii_lower(cuenta) if cuenta else ""
    items: List[Dict[str, Any]] = []

    for r in registros_dia:
        if cuenta_norm and _norm_ascii_lower(r["pestana"]) != cuenta_norm:
            continue
        etq_raw = r.get("etiqueta", "")
        marca_conf = _detectar_marca_etiqueta_bass(etq_raw)
        estado_cobro = _estado_cobro_etiqueta(etq_raw)
        if marca_conf["estado_conferencia"] == "NO ENTRÓ":
            estado_cobro = "NO_ENTRO"
        elif marca_conf["estado_conferencia"] == "DUPLICADO":
            estado_cobro = "DUPLICADO"
        if solo_sin_etiqueta and estado_cobro != "ABIERTO":
            continue

        prop = _evaluar_propuesta_pix(r, ctx["ev_por_dia"], historiales)
        if solo_dudosos and not prop["es_dudoso"]:
            continue

        etq_gen = r.get("etiqueta_gen")
        coincide_manual: Optional[bool] = None
        if etq_gen:
            coincide_manual = prop["cliente_propuesto"] == etq_gen

        items.append({
            "archivo": r["archivo"],
            "dia_archivo": r["dia_archivo"],
            "pestana": r["pestana"],
            "fila": r["fila"],
            "bloque": r["bloque"],
            "fecha": _fmt_fecha(r["dt"]),
            "hora": _fmt_hora(r["dt"]),
            "monto": r["monto"],
            "pagador": r["pagador"],
            "etiqueta_actual": etq_raw,
            "etiqueta_normalizada": etq_gen,
            "cliente_8_real": r.get("cliente_8"),
            "en_ventana_chat": bool(etg.es_en_ventana_cobertura_real(r)),
            "estado_cobro": estado_cobro,
            "estado_conferencia": marca_conf["estado_conferencia"],
            "cuenta_en_total": marca_conf["cuenta_en_total"],
            "marca_detectada": marca_conf["marca_detectada"],
            "motivo_marca": marca_conf["motivo_marca"],
            "cliente_propuesto": prop["cliente_propuesto"],
            "seguridad": prop["seguridad"],
            "es_dudoso": prop["es_dudoso"],
            "motivo": marca_conf["motivo_marca"] or prop["motivo"],
            "candidatos": prop["candidatos"],
            "coincide_con_manual": coincide_manual,
        })

    cuentas_disp = sorted({r["pestana"] for r in registros_dia})
    archivos_disp = sorted({r["archivo"] for r in registros_dia})

    return {
        "archivos": archivos_disp,
        "cuentas": cuentas_disp,
        "resumen": _resumen_items_propuestos(items),
        "items": items,
    }


def proponer_clientes_dia(
    dia: Any,
    incluir_zips: bool = True,
    cuenta: Optional[str] = None,
    solo_dudosos: bool = False,
    solo_sin_etiqueta: bool = False,
) -> Dict[str, Any]:
    """Lee los Pix del Bass de un día/fecha del Drive y propone clientes."""
    dia_num, fecha_obj, tiene_mes = _parse_dia_param(str(dia))
    if dia_num is None:
        raise ValueError(f"Fecha o día inválido: {dia}. Usa un día (ej. 28) o una fecha (ej. 2026-11-28 o 28/11/2026).")

    ctx = _cargar_contexto_bass(incluir_zips=incluir_zips)

    if tiene_mes and fecha_obj is not None:
        fechas_match = [
            f for f in ctx["fechas_disponibles"]
            if f["dia"] == fecha_obj.day and f["mes"] == fecha_obj.month and f["anio"] == fecha_obj.year
        ]
        if fechas_match:
            registros_dia = [r for r in ctx["registros"] if r["dia_archivo"] == fecha_obj.day]
        else:
            registros_dia = []
    else:
        registros_dia = [r for r in ctx["registros"] if r["dia_archivo"] == dia_num]

    if not registros_dia:
        disp_txt = ", ".join(f["etiqueta"] for f in ctx["fechas_disponibles"]) or "ninguno"
        raise DiaNoEncontradoError(
            f"No hay archivo Bass para «{dia}». Fechas disponibles: {disp_txt}."
        )

    res = proponer_clientes_lista_pix(
        registros_dia,
        incluir_zips=incluir_zips,
        usar_historial_causal=True,
        cuenta=cuenta,
        solo_dudosos=solo_dudosos,
        solo_sin_etiqueta=solo_sin_etiqueta,
    )
    res["dia"] = dia_num
    return res


# =============================================================================
# (b) Extracto Banco do Brasil (Drive, tabla pegada y extensión de Chrome)
# =============================================================================

_BB_IGNORAR_LINEA = (
    "saldo anterior",
    "saldo do dia",
    "saldo atual",
    "saldo bloqueado",
    "s a l d o",
    "extrato conta",
    "lancamentos",
    "data historico",
    "data balancete",
    "data movimento",
    "dt. balancete",
    "dt. movimento",
    "agencia:",
    "conta:",
    "total aplicacoes",
)


def _extraer_pagador_de_desc_bb(desc: str) -> str:
    """Extrae posible nombre de pagador si la línea BB es Pix/Transferencia (no ATM)."""
    if not desc:
        return ""
    dn = _norm_ascii_lower(desc)
    if "dep dinheiro" in dn or "atm" in dn or "dinheiro" in dn:
        return ""
    limpio = re.sub(
        r"(?i)\b(?:pix\s*[-–]?\s*recebido|pix\s+enviado|ted\s+recebida|transfer[eê]ncia\s+recebida|recebimento\s+pix)\b",
        " ",
        desc,
    )
    limpio = re.sub(r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b", " ", limpio)
    limpio = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", limpio)
    limpio = re.sub(r"\b\d{6,}\b", " ", limpio)
    limpio = re.sub(r"R\$\s*[\d.,]+|\([+-]\)", " ", limpio)
    limpio = re.sub(r"[^a-zA-ZÀ-ÿ\s]", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio.split()) >= 2:
        return limpio
    return ""


def _resolver_dt_deposito_bb(fecha_raw: Any, hora_raw: Optional[str]) -> Tuple[Optional[datetime.datetime], bool]:
    """Combina fecha + hora de un depósito BB. Devuelve `(dt, tiene_hora_real)`."""
    hms = _parse_hora_hhmmss(hora_raw)
    dt: Optional[datetime.datetime] = None
    tiene_hora = False

    if isinstance(fecha_raw, datetime.datetime):
        dt = fecha_raw
        if dt.hour != 0 or dt.minute != 0 or dt.second != 0:
            tiene_hora = True
    elif isinstance(fecha_raw, datetime.date):
        dt = datetime.datetime(fecha_raw.year, fecha_raw.month, fecha_raw.day, 0, 0, 0)
    elif isinstance(fecha_raw, str) and fecha_raw.strip():
        dt_p, h_p = _parse_fecha_y_hora_csv(fecha_raw, hora_raw or "")
        if dt_p is not None:
            dt = dt_p
            if h_p is not None or (dt.hour != 0 or dt.minute != 0 or dt.second != 0):
                tiene_hora = True

    if dt is None:
        return None, False

    if hms is not None:
        dt = dt.replace(hour=hms[0], minute=hms[1], second=hms[2])
        tiene_hora = True
    elif not tiene_hora:
        # Sin hora real: centrar al mediodía para cubrir todo el día con ventana ±720 min
        dt = dt.replace(hour=12, minute=0, second=0)

    return dt, tiene_hora


def _proponer_cliente_deposito_bb(
    dep: Dict[str, Any],
    ctx_bass: Dict[str, Any],
    bb_por_doc: Dict[str, List[Dict[str, Any]]],
    bb_por_monto: Dict[float, Counter],
) -> Dict[str, Any]:
    """Propone cliente para un depósito del Banco do Brasil sin inventar datos."""
    etg = _get_etg()
    ab_mod = _get_abiertos_mod()
    monto = round(float(dep["monto"]), 2)
    desc = dep.get("desc") or dep.get("descripcion") or ""
    doc_raw = dep.get("doc_id") or dep.get("id_transaccion_pix")
    doc_id = str(doc_raw).strip() if doc_raw is not None and str(doc_raw).strip() else None

    fecha_dt, tiene_hora_real = _resolver_dt_deposito_bb(dep.get("fecha"), dep.get("hora"))
    ventana_chat = 300 if tiene_hora_real else 720

    # 1. Revisar si el documento ya figura en el extracto BB del mes
    duplicado_en_bb = False
    etiqueta_existente_bb = ""
    if doc_id and doc_id in bb_por_doc:
        for prev in bb_por_doc[doc_id]:
            if abs(prev["monto"] - monto) <= 0.02:
                duplicado_en_bb = True
                if prev.get("etiqueta"):
                    etiqueta_existente_bb = prev["etiqueta"]
                    break

    # 2. Si viene nombre en descripción (Pix recibido), cruzar con historial de pagadores Bass + chats
    pagador_desc = _extraer_pagador_de_desc_bb(desc)
    pag_norm = etg.norm_texto(pagador_desc) if pagador_desc else ""
    if pag_norm:
        pix_sim = {
            "dia_archivo": 99,
            "pagador_norm": pag_norm,
            "dt": fecha_dt,
            "monto": monto,
        }
        prop = _evaluar_propuesta_pix(
            pix_sim,
            ctx_bass["ev_por_dia"],
            {99: ctx_bass["hist_completo"]},
            ventana_min=ventana_chat,
        )
        if prop["cliente_propuesto"]:
            prop["pagador_detectado"] = pagador_desc
            prop["duplicado_en_bb"] = duplicado_en_bb
            prop["etiqueta_existente_bb"] = etiqueta_existente_bb
            return prop

    # 3. Si el documento ya tenía etiqueta de cliente en BB del mes
    if etiqueta_existente_bb and ab_mod.es_etiqueta_cliente(etiqueta_existente_bb) == "cliente":
        cli_norm = etg.norm_etiqueta_generica(etiqueta_existente_bb) or etiqueta_existente_bb
        return {
            "cliente_propuesto": cli_norm,
            "seguridad": "ALTA",
            "es_dudoso": False,
            "motivo": f"Documento {doc_id} ya figura en Banco do Brasil anotado para {etiqueta_existente_bb}.",
            "candidatos": [{"cliente": cli_norm, "origen": "extracto BB del mes", "exacto": True}],
            "pagador_detectado": pagador_desc,
            "duplicado_en_bb": True,
            "etiqueta_existente_bb": etiqueta_existente_bb,
        }

    # 4. Cruzar monto + fecha (y hora si existe) con los chats de WhatsApp
    if fecha_dt is not None:
        pix_sim = {
            "dia_archivo": 99,
            "pagador_norm": pag_norm,
            "dt": fecha_dt,
            "monto": monto,
        }
        cands = etg.buscar_candidatos_chat(pix_sim, ctx_bass["ev_por_dia"], ventana_min=ventana_chat)
        exactos = {k: v for k, v in cands.items() if v["es_exacto"]}
        if exactos:
            mejor_cli = etg.predecir_desde_candidatos(exactos)
            diff_m = int(exactos[mejor_cli]["diff_min"])
            seg = "ALTA" if len(exactos) == 1 else "MEDIA"
            suf_hora = f" (±{diff_m} min)" if tiene_hora_real else ""
            motivo = (
                f"Coincide por monto exacto con comprobante en el grupo de {mejor_cli}{suf_hora}."
                if len(exactos) == 1
                else f"Hay {len(exactos)} grupos con ese mismo monto ese día; {mejor_cli} es el más cercano{suf_hora}."
            )
            return {
                "cliente_propuesto": mejor_cli,
                "seguridad": seg,
                "es_dudoso": len(exactos) > 1,
                "motivo": motivo,
                "candidatos": [
                    {"cliente": k, "origen": "comprobante en grupo", "exacto": True, "diferencia_min": int(v["diff_min"])}
                    for k, v in sorted(exactos.items(), key=lambda kv: kv[1]["score"])
                ],
                "pagador_detectado": pagador_desc,
                "duplicado_en_bb": duplicado_en_bb,
                "etiqueta_existente_bb": etiqueta_existente_bb,
            }

    # 5. Depósito en efectivo ATM sin nombre: pista débil si el monto exacto es habitual de un solo cliente en BB
    es_atm = "dep dinheiro" in _norm_ascii_lower(desc) or "atm" in _norm_ascii_lower(desc)
    cnt_monto = bb_por_monto.get(monto, Counter())
    if cnt_monto:
        top_cli, top_n = cnt_monto.most_common(1)[0]
        tot_m = sum(cnt_monto.values())
        if top_n >= 3 and (top_n / tot_m) >= 0.75:
            return {
                "cliente_propuesto": top_cli,
                "seguridad": "BAJA",
                "es_dudoso": True,
                "motivo": (
                    f"Depósito en cajero sin nombre. Solo como pista: R$ {monto:,.2f} se anotó "
                    f"{top_n}/{tot_m} veces para {top_cli} en BB; confirmar con foto del recibo."
                ),
                "candidatos": [
                    {"cliente": c, "origen": f"monto repetido en BB ({n} veces)", "exacto": False}
                    for c, n in cnt_monto.most_common(3)
                ],
                "pagador_detectado": pagador_desc,
                "duplicado_en_bb": duplicado_en_bb,
                "etiqueta_existente_bb": etiqueta_existente_bb,
            }

    motivo_sin = (
        "Depósito en efectivo en cajero (ATM) sin nombre: confirmar con el recibo enviado en el grupo."
        if es_atm
        else "Sin coincidencia en grupos ni historial; revisar comprobante."
    )
    return {
        "cliente_propuesto": None,
        "seguridad": "SIN_PROPUESTA",
        "es_dudoso": True,
        "motivo": motivo_sin,
        "candidatos": [],
        "pagador_detectado": pagador_desc,
        "duplicado_en_bb": duplicado_en_bb,
        "etiqueta_existente_bb": etiqueta_existente_bb,
    }


def _indices_bb(bb_all: List[Dict[str, Any]]) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[float, Counter]]:
    etg = _get_etg()
    ab_mod = _get_abiertos_mod()
    bb_por_doc: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    bb_por_monto: Dict[float, Counter] = defaultdict(Counter)
    for b in bb_all:
        if b.get("doc_id") is not None and str(b["doc_id"]).strip():
            bb_por_doc[str(b["doc_id"]).strip()].append(b)
        et = b.get("etiqueta", "")
        if ab_mod.es_etiqueta_cliente(et) == "cliente":
            cli = etg.norm_etiqueta_generica(et) or et.strip().lower()
            bb_por_monto[round(float(b["monto"]), 2)][cli] += 1
    return bb_por_doc, bb_por_monto


def parsear_tabla_pegada_bb(texto: str, fecha_defecto: Optional[str] = None) -> Tuple[List[Dict[str, Any]], int]:
    """Parsea líneas pegadas del portal del Banco do Brasil o Google Sheets reusando abiertos.parse_bb_fila."""
    ab_mod = _get_abiertos_mod()
    _, fecha_def_obj, _ = _parse_dia_param(fecha_defecto)
    filas_validas: List[Dict[str, Any]] = []
    ignoradas = 0

    for idx_lin, linea_raw in enumerate(texto.splitlines(), 1):
        linea = linea_raw.strip()
        if not linea:
            continue
        low = _norm_ascii_lower(linea)
        if any(k in low for k in _BB_IGNORAR_LINEA):
            ignoradas += 1
            continue

        marca_conf = detectar_marca_conferencia(linea)
        linea_para_parse = marca_conf["linea_limpia"] or linea

        if "\t" in linea_para_parse:
            celdas_raw = [c.strip() for c in linea_para_parse.split("\t")]
        elif ";" in linea_para_parse:
            celdas_raw = [c.strip() for c in linea_para_parse.split(";")]
        elif "|" in linea_para_parse:
            celdas_raw = [c.strip() for c in linea_para_parse.split("|")]
        else:
            celdas_raw = [c.strip() for c in re.split(r"\s{2,}", linea_para_parse)]

        celdas_prep: List[Any] = []
        hora_encontrada: Optional[str] = None
        es_debito_explicito = False

        for c in celdas_raw:
            if not c:
                continue
            cu = c.upper()
            if (
                cu in ("D", "DEBITO", "DÉBITO", "(-)")
                or re.search(r"[\d\.]+,\d{2}\s*(?:\(-\)|D$)", c, re.I)
                or re.match(r"^(?:R\$\s*)?-\s*[\d.,]+$", c, re.I)
            ):
                es_debito_explicito = True

            # Extraer hora si viene en la celda (sola o junto a la fecha)
            m_h = re.search(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b", c)
            if m_h and hora_encontrada is None:
                hora_encontrada = m_h.group(1)

            # Si la celda es solo una hora, no pasarla a textos_extra de parse_bb_fila
            if re.fullmatch(r"\d{1,2}:\d{2}(?::\d{2})?", c):
                continue

            # Fecha en formato dd/mm/yyyy o yyyy-mm-dd -> datetime para abiertos.parse_bb_fila
            m_f_dmy = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2,4})(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?", c)
            m_f_iso = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?", c)
            if m_f_dmy:
                dd, mo, yy = int(m_f_dmy.group(1)), int(m_f_dmy.group(2)), int(m_f_dmy.group(3))
                if yy < 100:
                    yy += 2000
                try:
                    celdas_prep.append(datetime.datetime(yy, mo, dd))
                    continue
                except ValueError:
                    pass
            elif m_f_iso:
                try:
                    celdas_prep.append(
                        datetime.datetime(int(m_f_iso.group(1)), int(m_f_iso.group(2)), int(m_f_iso.group(3)))
                    )
                    continue
                except ValueError:
                    pass

            # Normalizar sufijo 'C'/'D' del portal web del BB al formato (+)/(-) que espera parse_bb_fila
            m_cd = re.fullmatch(r"(?:R\$\s*)?([\d\.]+,\d{2})\s*([CD])", c, re.I)
            if m_cd:
                signo = "+" if m_cd.group(2).upper() == "C" else "-"
                celdas_prep.append(f"{m_cd.group(1)} ({signo})")
                continue

            # Número puro grande (doc_id)
            if re.fullmatch(r"\d{6,16}", c):
                celdas_prep.append(int(c))
                continue

            # Monto con R$ o coma sin (+)/(-)
            m_rs = re.fullmatch(r"(?:R\$\s*)?([\d\.]+,\d{2})", c, re.I)
            if m_rs and not es_debito_explicito:
                celdas_prep.append(f"{m_rs.group(1)} (+)")
                continue

            celdas_prep.append(c)

        if es_debito_explicito:
            ignoradas += 1
            continue

        reg = ab_mod.parse_bb_fila(celdas_prep)
        if not reg:
            if marca_conf["estado_conferencia"] == "POR CONFIRMAR":
                filas_validas.append({
                    "fecha": datetime.datetime(fecha_def_obj.year, fecha_def_obj.month, fecha_def_obj.day) if fecha_def_obj else None,
                    "hora": hora_encontrada,
                    "doc_id": None,
                    "desc": linea,
                    "desc_norm": ab_mod.norm_texto(linea),
                    "monto": 0.0,
                    "etiqueta": "",
                    "fila": idx_lin,
                    "estado_conferencia": "POR CONFIRMAR",
                    "cuenta_en_total": False,
                    "marca_detectada": marca_conf["marca_detectada"],
                    "motivo_marca": marca_conf["motivo_marca"],
                })
                continue
            ignoradas += 1
            continue

        if reg["fecha"] is None and fecha_def_obj is not None:
            reg["fecha"] = datetime.datetime(fecha_def_obj.year, fecha_def_obj.month, fecha_def_obj.day)
        reg["hora"] = hora_encontrada
        reg["fila"] = idx_lin
        reg["estado_conferencia"] = marca_conf["estado_conferencia"]
        reg["cuenta_en_total"] = marca_conf["cuenta_en_total"]
        reg["marca_detectada"] = marca_conf["marca_detectada"]
        reg["motivo_marca"] = marca_conf["motivo_marca"]
        filas_validas.append(reg)

    return filas_validas, ignoradas


def analizar_depositos_bb(
    depositos: List[Dict[str, Any]],
    incluir_zips: bool = False,
    origen: str = "BANCO_DO_BRASIL",
    cuenta: Optional[str] = None,
) -> Dict[str, Any]:
    """Propone cliente + seguridad para una lista de depósitos del Banco do Brasil."""
    ctx_bass = _cargar_contexto_bass(incluir_zips=incluir_zips)
    ctx_ab = _cargar_contexto_abiertos()
    bb_por_doc, bb_por_monto = _indices_bb(ctx_ab["bb_all"])

    items: List[Dict[str, Any]] = []
    for i, dep in enumerate(depositos, 1):
        estado_conf = dep.get("estado_conferencia", "OK")
        cuenta_en_total = bool(dep.get("cuenta_en_total", estado_conf == "OK"))
        marca_det = dep.get("marca_detectada")
        motivo_marca = dep.get("motivo_marca", "")

        prop = _proponer_cliente_deposito_bb(dep, ctx_bass, bb_por_doc, bb_por_monto)
        etq_act = (dep.get("etiqueta") or "").strip()
        etq_bb = (prop.get("etiqueta_existente_bb") or "").strip()
        etq_efectiva = etq_act or etq_bb
        estado_cobro = _estado_cobro_etiqueta(etq_efectiva)
        if estado_conf == "NO ENTRÓ":
            estado_cobro = "NO_ENTRO"
        elif estado_conf == "DUPLICADO":
            estado_cobro = "DUPLICADO"
        elif estado_conf == "POR CONFIRMAR":
            estado_cobro = "POR_CONFIRMAR"

        motivo_final = f"{motivo_marca} {prop['motivo']}".strip() if motivo_marca else prop["motivo"]
        items.append({
            "fila": dep.get("fila", i),
            "fecha": _fmt_fecha(dep.get("fecha")),
            "hora": dep.get("hora"),
            "doc_id": dep.get("doc_id") or dep.get("id_transaccion_pix"),
            "descripcion": dep.get("desc") or dep.get("descripcion") or "",
            "monto": round(float(dep["monto"]), 2),
            "etiqueta_actual": etq_act,
            "estado_cobro": estado_cobro,
            "estado_conferencia": estado_conf,
            "cuenta_en_total": cuenta_en_total,
            "marca_detectada": marca_det,
            "motivo_marca": motivo_marca,
            "pagador_detectado": prop.get("pagador_detectado", ""),
            "duplicado_en_bb": bool(prop.get("duplicado_en_bb", False)),
            "etiqueta_existente_bb": etq_bb,
            "cliente_propuesto": prop["cliente_propuesto"],
            "seguridad": prop["seguridad"],
            "es_dudoso": prop["es_dudoso"] or (not cuenta_en_total),
            "motivo": motivo_final,
            "candidatos": prop["candidatos"],
        })

    nombre_cuenta = (cuenta or "").strip() or os.getenv("BB_CUENTA_ETIQUETA", "Banco do Brasil")
    return {
        "origen": origen,
        "cuenta": nombre_cuenta,
        "resumen": _resumen_items_propuestos(items),
        "items": items,
    }


def obtener_extracto_bb_drive(
    fecha: Optional[str] = None,
    solo_sin_etiqueta: bool = False,
    solo_dudosos: bool = False,
    incluir_zips: bool = False,
) -> Dict[str, Any]:
    """Lee el extracto BB del Drive vía abiertos.py y propone clientes."""
    ctx_ab = _cargar_contexto_abiertos()
    dia_num, fecha_obj, tiene_mes = _parse_dia_param(fecha)
    filas = ctx_ab["bb_all"]

    if tiene_mes and fecha_obj is not None:
        filas = [
            f for f in filas
            if f.get("fecha") is not None
            and (f["fecha"].date() if isinstance(f["fecha"], datetime.datetime) else f["fecha"]) == fecha_obj
        ]
    elif dia_num is not None:
        filas = [
            f for f in filas
            if f.get("fecha") is not None
            and (f["fecha"].date() if isinstance(f["fecha"], datetime.datetime) else f["fecha"]).day == dia_num
        ]

    if solo_sin_etiqueta:
        ab_mod = _get_abiertos_mod()
        filas = [f for f in filas if ab_mod.es_etiqueta_cliente(f.get("etiqueta", "")) == "vacia"]

    res = analizar_depositos_bb(filas, incluir_zips=incluir_zips, origen="DRIVE_BB")
    if solo_dudosos:
        res["items"] = [it for it in res["items"] if it["es_dudoso"]]
        res["resumen"] = _resumen_items_propuestos(res["items"])
    return res


# =============================================================================
# (c) Abiertos (Pix y BB) reusando abiertos.py + sugerencia de cliente
# =============================================================================


def _sugerir_cliente_abierto_pix(
    ab: Dict[str, Any],
    ctx_bass: Dict[str, Any],
) -> Dict[str, Any]:
    """Marca de qué cliente podría ser un abierto de Pix usando historial + chats (±2 días)."""
    etg = _get_etg()
    pag_norm = etg.norm_texto(ab.get("pagador", ""))
    hist_comp = ctx_bass["hist_completo"]

    ev_por_dia = ctx_bass["ev_por_dia"]
    cands_chat: Dict[str, Any] = {}
    f_ab = ab.get("fecha")
    if isinstance(f_ab, datetime.datetime):
        dt_base = f_ab
    elif isinstance(f_ab, datetime.date):
        dt_base = datetime.datetime(f_ab.year, f_ab.month, f_ab.day, 12, 0)
    else:
        dt_base = None

    if dt_base is not None:
        for delta_d in (0, 1, -1, 2, -2):
            dt_try = dt_base + datetime.timedelta(days=delta_d)
            pix_sim = {
                "dia_archivo": 99,
                "pagador_norm": pag_norm,
                "dt": dt_try,
                "monto": round(float(ab["monto"]), 2),
            }
            c_d = etg.buscar_candidatos_chat(pix_sim, ev_por_dia, ventana_min=720)
            for cli, info in c_d.items():
                if info["es_exacto"] or info["hint_match"]:
                    if cli not in cands_chat or info["score"] < cands_chat[cli]["score"]:
                        cands_chat[cli] = info

    pix_eval = {
        "dia_archivo": 99,
        "pagador_norm": pag_norm,
        "dt": dt_base,
        "monto": round(float(ab["monto"]), 2),
    }
    return _evaluar_propuesta_pix(
        pix_eval,
        ev_por_dia,
        {99: hist_comp},
        ventana_min=720,
        cands_chat_override=cands_chat,
    )


def armar_abiertos(
    tipo: str = "todos",
    dia: Optional[str] = None,
    solo_pendientes: bool = False,
    solo_con_sugerencia: bool = False,
    incluir_zips: bool = False,
) -> Dict[str, Any]:
    """Arma el estado de abiertos (Drive Pix, Drive BB y opcionalmente los sin etiqueta de un día Bass).
    Reusa las funciones públicas de abiertos.py (cargar_abiertos_pix, cargar_bass_todos, cargar_bb,
    es_etiqueta_cliente); abiertos.main() solo imprime a stdout por lo que el cruce se retorna aquí como dict."""
    ab_mod = _get_abiertos_mod()
    ctx_ab = _cargar_contexto_abiertos()
    ctx_bass = _cargar_contexto_bass(incluir_zips=incluir_zips)

    idx_exacto: Dict[Tuple[float, str], List[Dict[str, Any]]] = defaultdict(list)
    for b in ctx_ab["bass_all"]:
        idx_exacto[(round(b["monto"], 2), b["pagador_norm"])].append(b)

    abiertos_pix_out: List[Dict[str, Any]] = []
    if tipo in ("todos", "pix"):
        for ab in ctx_ab["abiertos_pix"]:
            key = (round(ab["monto"], 2), ab["pagador_norm"])
            cands = idx_exacto.get(key, [])
            f_ab = ab["fecha"].date() if isinstance(ab["fecha"], datetime.datetime) else ab["fecha"]
            matches = [
                m for m in cands
                if m["fecha"] is None or f_ab is None or m["fecha"].date() == f_ab
            ]

            con_cli = [m for m in matches if ab_mod.es_etiqueta_cliente(m["etiqueta"]) == "cliente"]
            con_verif = [m for m in matches if ab_mod.es_etiqueta_cliente(m["etiqueta"]) == "verif"]
            con_int = [m for m in matches if ab_mod.es_etiqueta_cliente(m["etiqueta"]) == "interna"]

            estado = "PENDIENTE"
            etiqueta_resuelta = ""
            archivo_resuelto = ""
            dias_hasta_etiqueta: Optional[int] = None

            if con_cli:
                estado = "YA_CON_CLIENTE"
                elegido = sorted(con_cli, key=lambda x: x["fecha_archivo"] or datetime.date.min)[-1]
                etiqueta_resuelta = elegido["etiqueta"]
                archivo_resuelto = elegido["archivo"]
                if f_ab and elegido["fecha_archivo"]:
                    dias_hasta_etiqueta = (elegido["fecha_archivo"] - f_ab).days
            elif con_verif:
                estado = "EN_VERIF"
                m0 = sorted(con_verif, key=lambda x: x["fecha_archivo"] or datetime.date.min)[-1]
                etiqueta_resuelta = m0["etiqueta"]
                archivo_resuelto = m0["archivo"]
            elif con_int:
                estado = "INTERNO"
                etiqueta_resuelta = con_int[-1]["etiqueta"]
                archivo_resuelto = con_int[-1]["archivo"]

            sug = (
                _sugerir_cliente_abierto_pix(ab, ctx_bass)
                if estado == "PENDIENTE"
                else {
                    "cliente_propuesto": None,
                    "seguridad": "ALTA" if estado == "YA_CON_CLIENTE" else "SIN_PROPUESTA",
                    "es_dudoso": False,
                    "motivo": f"Ya anotado como '{etiqueta_resuelta}' en {archivo_resuelto}." if etiqueta_resuelta else "",
                    "candidatos": [],
                }
            )

            if solo_pendientes and estado != "PENDIENTE":
                continue
            if solo_con_sugerencia and not sug.get("cliente_propuesto"):
                continue

            abiertos_pix_out.append({
                "origen": "ABIERTOS_PIX",
                "cuenta": ab["cuenta"],
                "fila": ab["fila"],
                "fecha": _fmt_fecha(ab["fecha"]),
                "hora": _fmt_hora(ab["fecha"]),
                "pagador": ab["pagador"],
                "monto": ab["monto"],
                "estado": estado,
                "etiqueta_resuelta": etiqueta_resuelta,
                "archivo_resuelto": archivo_resuelto,
                "dias_hasta_etiqueta": dias_hasta_etiqueta,
                "cliente_sugerido": sug["cliente_propuesto"],
                "seguridad": sug["seguridad"],
                "motivo_sugerencia": sug["motivo"],
                "candidatos": sug["candidatos"],
            })

    # Abiertos Banco do Brasil
    abiertos_bb_out: List[Dict[str, Any]] = []
    if tipo in ("todos", "bb"):
        bb_por_doc, bb_por_monto = _indices_bb(ctx_ab["bb_all"])
        bb_por_fm: Dict[Tuple[Any, float], List[Dict[str, Any]]] = defaultdict(list)
        for b in ctx_ab["bb_all"]:
            fd = b["fecha"].date() if isinstance(b["fecha"], datetime.datetime) else b["fecha"]
            bb_por_fm[(fd, round(b["monto"], 2))].append(b)

        for a in ctx_ab["ab_bb"]:
            fd = a["fecha"].date() if isinstance(a["fecha"], datetime.datetime) else a["fecha"]
            doc_key = str(a["doc_id"]).strip() if a.get("doc_id") is not None else ""
            cands = []
            if doc_key and doc_key in bb_por_doc:
                cands = [x for x in bb_por_doc[doc_key] if abs(x["monto"] - a["monto"]) < 0.02]
            if not cands:
                cands = bb_por_fm.get((fd, round(a["monto"], 2)), [])

            con_et = [x for x in cands if x["etiqueta"]]
            estado = "PENDIENTE"
            etiqueta_resuelta = ""
            if con_et:
                et = con_et[0]["etiqueta"]
                cls = ab_mod.es_etiqueta_cliente(et)
                etiqueta_resuelta = et
                estado = {
                    "cliente": "YA_CON_CLIENTE",
                    "verif": "EN_VERIF",
                    "interna": "INTERNO",
                }.get(cls, "PENDIENTE")

            sug = (
                _proponer_cliente_deposito_bb(a, ctx_bass, {}, bb_por_monto)
                if estado == "PENDIENTE"
                else {
                    "cliente_propuesto": None,
                    "seguridad": "ALTA" if estado == "YA_CON_CLIENTE" else "SIN_PROPUESTA",
                    "motivo": f"Ya figura en extracto BB como '{etiqueta_resuelta}'.",
                    "candidatos": [],
                }
            )

            if solo_pendientes and estado != "PENDIENTE":
                continue
            if solo_con_sugerencia and not sug.get("cliente_propuesto"):
                continue

            abiertos_bb_out.append({
                "origen": "ABIERTOS_BB",
                "cuenta": "BANCO DO BRASIL",
                "fila": a["fila"],
                "fecha": _fmt_fecha(a["fecha"]),
                "doc_id": a["doc_id"],
                "descripcion": a["desc"],
                "monto": a["monto"],
                "estado": estado,
                "etiqueta_resuelta": etiqueta_resuelta,
                "cliente_sugerido": sug["cliente_propuesto"],
                "seguridad": sug["seguridad"],
                "motivo_sugerencia": sug["motivo"],
                "candidatos": sug["candidatos"],
            })

    # Abiertos armados desde un día puntual de Bass (Pix sin etiqueta que pasan al día siguiente)
    abiertos_del_dia: List[Dict[str, Any]] = []
    if dia is not None:
        dia_res = proponer_clientes_dia(
            dia,
            incluir_zips=incluir_zips,
            solo_sin_etiqueta=True,
        )
        for it in dia_res["items"]:
            if solo_con_sugerencia and not it["cliente_propuesto"]:
                continue
            abiertos_del_dia.append({
                "origen": f"BASS_DIA_{dia_res['dia']}",
                "cuenta": it["pestana"],
                "fila": it["fila"],
                "fecha": it["fecha"],
                "hora": it["hora"],
                "pagador": it["pagador"],
                "monto": it["monto"],
                "estado": "PENDIENTE",
                "etiqueta_resuelta": "",
                "cliente_sugerido": it["cliente_propuesto"],
                "seguridad": it["seguridad"],
                "motivo_sugerencia": it["motivo"],
                "candidatos": it["candidatos"],
            })

    cnt_pix = Counter(x["estado"] for x in abiertos_pix_out)
    cnt_bb = Counter(x["estado"] for x in abiertos_bb_out)

    return {
        "resumen": {
            "pix_total": len(abiertos_pix_out),
            "pix_pendientes": cnt_pix.get("PENDIENTE", 0),
            "pix_ya_con_cliente": cnt_pix.get("YA_CON_CLIENTE", 0),
            "pix_en_verif": cnt_pix.get("EN_VERIF", 0),
            "pix_internos": cnt_pix.get("INTERNO", 0),
            "pix_con_sugerencia": sum(1 for x in abiertos_pix_out if x.get("cliente_sugerido")),
            "bb_total": len(abiertos_bb_out),
            "bb_pendientes": cnt_bb.get("PENDIENTE", 0),
            "bb_ya_con_cliente": cnt_bb.get("YA_CON_CLIENTE", 0),
            "bb_en_verif": cnt_bb.get("EN_VERIF", 0),
            "del_dia_total": len(abiertos_del_dia),
            "del_dia_con_sugerencia": sum(1 for x in abiertos_del_dia if x.get("cliente_sugerido")),
            "filas_anomalas_en_archivo": len(ctx_ab["sin_parsear"]),
        },
        "abiertos_pix": abiertos_pix_out,
        "abiertos_bb": abiertos_bb_out,
        "abiertos_del_dia": abiertos_del_dia,
    }


# =============================================================================
# Búsqueda rápida de Conferencia («¿ya llegó este Pix?», «¿ya se cobró?»)
# =============================================================================


def buscar_pix_conferencia(
    monto: Optional[float] = None,
    hora: Optional[str] = None,
    pagador: Optional[str] = None,
    fecha: Optional[str] = None,
    tolerancia_monto: float = 0.05,
    ventana_min: int = 120,
    fuente: str = "todos",
    limite: int = 60,
) -> Dict[str, Any]:
    """Busca si un Pix/depósito ya llegó y si ya fue cobrado/anotado en Bass, BB o Abiertos."""
    if monto is None and not (pagador and pagador.strip()) and not fecha:
        raise ValueError("Indica al menos un monto, un nombre de pagador o una fecha para buscar.")

    etg = _get_etg()
    ctx_bass = _cargar_contexto_bass(incluir_zips=False)
    ctx_ab = _cargar_contexto_abiertos()

    dia_num, fecha_obj, tiene_mes = _parse_dia_param(fecha)
    if fecha and dia_num is None:
        raise ValueError(f"Fecha inválida: {fecha}. Usa YYYY-MM-DD, DD/MM/YYYY o un número de día.")

    min_buscado = _parse_hora_minutos(hora)
    pag_buscado = etg.norm_texto(pagador) if pagador else ""

    coincidencias: List[Dict[str, Any]] = []

    # 1. Buscar en Bass
    if fuente in ("todos", "bass"):
        for r in ctx_bass["registros"]:
            dt_r = r.get("dt")
            if tiene_mes and fecha_obj is not None:
                if dt_r is None or dt_r.date() != fecha_obj:
                    continue
            elif dia_num is not None:
                dia_dt = dt_r.day if dt_r is not None else None
                if r["dia_archivo"] != dia_num and dia_dt != dia_num:
                    continue

            if monto is not None and abs(r["monto"] - monto) > tolerancia_monto:
                continue
            if pag_buscado and pag_buscado not in r["pagador_norm"]:
                continue

            diff_m: Optional[int] = None
            if min_buscado is not None and dt_r is not None:
                min_r = dt_r.hour * 60 + dt_r.minute
                diff_m = abs(min_r - min_buscado)
                if diff_m > ventana_min:
                    continue

            estado = _estado_cobro_etiqueta(r.get("etiqueta", ""))
            hist_dia = ctx_bass["historiales_causales"].get(r["dia_archivo"], ctx_bass["hist_completo"])
            prop = _evaluar_propuesta_pix(r, ctx_bass["ev_por_dia"], {r["dia_archivo"]: hist_dia})

            coincidencias.append({
                "fuente": "Bass",
                "archivo": r["archivo"],
                "cuenta": r["pestana"],
                "fila": r["fila"],
                "fecha": _fmt_fecha(dt_r),
                "hora": _fmt_hora(dt_r),
                "diferencia_min": diff_m,
                "monto": r["monto"],
                "pagador": r["pagador"],
                "etiqueta_actual": r.get("etiqueta", ""),
                "estado_cobro": estado,
                "ya_cobrado": estado == "COBRADO",
                "cliente_propuesto": prop["cliente_propuesto"],
                "seguridad": prop["seguridad"],
                "motivo": prop["motivo"],
            })

    # 2. Buscar en Banco do Brasil
    if fuente in ("todos", "bb"):
        for b in ctx_ab["bb_all"]:
            f_b = b["fecha"].date() if isinstance(b.get("fecha"), datetime.datetime) else b.get("fecha")
            if tiene_mes and fecha_obj is not None:
                if f_b != fecha_obj:
                    continue
            elif dia_num is not None:
                if f_b is None or f_b.day != dia_num:
                    continue

            if monto is not None and abs(b["monto"] - monto) > tolerancia_monto:
                continue
            desc_norm = etg.norm_texto(b.get("desc", "") + " " + b.get("etiqueta", ""))
            if pag_buscado and pag_buscado not in desc_norm:
                continue

            estado = _estado_cobro_etiqueta(b.get("etiqueta", ""))
            coincidencias.append({
                "fuente": "Banco do Brasil",
                "archivo": "banco de brasil noviembre.xlsx",
                "cuenta": "Banco do Brasil",
                "fila": b["fila"],
                "fecha": _fmt_fecha(b.get("fecha")),
                "hora": None,
                "diferencia_min": None,
                "monto": b["monto"],
                "pagador": b.get("desc", ""),
                "etiqueta_actual": b.get("etiqueta", ""),
                "estado_cobro": estado,
                "ya_cobrado": estado == "COBRADO",
                "cliente_propuesto": None,
                "seguridad": "ALTA" if estado == "COBRADO" else "SIN_PROPUESTA",
                "motivo": f"Documento {b.get('doc_id') or 'sin número'} en extracto BB.",
            })

    # 3. Buscar en Abiertos Pix
    if fuente in ("todos", "abiertos"):
        for ab in ctx_ab["abiertos_pix"]:
            f_a = ab["fecha"].date() if isinstance(ab.get("fecha"), datetime.datetime) else ab.get("fecha")
            if tiene_mes and fecha_obj is not None:
                if f_a != fecha_obj:
                    continue
            elif dia_num is not None:
                if f_a is None or f_a.day != dia_num:
                    continue

            if monto is not None and abs(ab["monto"] - monto) > tolerancia_monto:
                continue
            pag_a_norm = etg.norm_texto(ab.get("pagador", ""))
            if pag_buscado and pag_buscado not in pag_a_norm:
                continue

            diff_m = None
            if min_buscado is not None and isinstance(ab.get("fecha"), datetime.datetime):
                min_a = ab["fecha"].hour * 60 + ab["fecha"].minute
                diff_m = abs(min_a - min_buscado)
                if diff_m > ventana_min:
                    continue

            coincidencias.append({
                "fuente": "Abiertos",
                "archivo": "abiertos noviembre.xlsx",
                "cuenta": ab["cuenta"],
                "fila": ab["fila"],
                "fecha": _fmt_fecha(ab.get("fecha")),
                "hora": _fmt_hora(ab.get("fecha")),
                "diferencia_min": diff_m,
                "monto": ab["monto"],
                "pagador": ab["pagador"],
                "etiqueta_actual": "",
                "estado_cobro": "ABIERTO",
                "ya_cobrado": False,
                "cliente_propuesto": None,
                "seguridad": "SIN_PROPUESTA",
                "motivo": "Figura en la lista de abiertos (sin asignar todavía).",
            })

    coincidencias.sort(
        key=lambda x: (
            x["diferencia_min"] if x["diferencia_min"] is not None else 9999,
            -(int((re.sub(r"\D", "", x["fecha"] or "0")[:8]) or "0")),
        )
    )

    # Calcular conteos ANTES de truncar al límite de visualización
    total_encontradas = len(coincidencias)
    cobrados = [c for c in coincidencias if c["ya_cobrado"]]
    abiertos = [c for c in coincidencias if c["estado_cobro"] == "ABIERTO"]
    en_verif = [c for c in coincidencias if c["estado_cobro"] == "VERIF"]

    coincidencias_mostradas = coincidencias[:limite]
    llego = total_encontradas > 0
    posible_duplicado = len(cobrados) >= 1

    if not llego:
        semaforo = "ROJO"
        estado_resumen = "No aparece todavía en las listas cargadas (Bass, Banco do Brasil ni Abiertos)."
    elif len(cobrados) == 1 and len(abiertos) == 0:
        c0 = cobrados[0]
        semaforo = "VERDE_COBRADO"
        estado_resumen = (
            f"Sí llegó y YA FUE COBRADO / ANOTADO para «{c0['etiqueta_actual']}» "
            f"({c0['cuenta']}, {c0['fecha']} {c0['hora'] or ''}). Cuidado con doble cobro."
        )
    elif len(cobrados) == 1 and len(abiertos) >= 1:
        c0 = cobrados[0]
        semaforo = "AMARILLO"
        estado_resumen = (
            f"ATENCIÓN: Sí llegó y YA FUE COBRADO para «{c0['etiqueta_actual']}» "
            f"({c0['cuenta']}, {c0['fecha']} {c0['hora'] or ''}), aunque aún figura en {len(abiertos)} registro(s) abierto(s). "
            "Cuidado con doble cobro."
        )
    elif len(cobrados) > 1:
        semaforo = "AMARILLO"
        estado_resumen = (
            f"Hay {total_encontradas} movimientos coincidentes ({len(cobrados)} ya cobrados y "
            f"{len(abiertos)} abiertos). Revisa hora exacta y nombre del pagador."
        )
    elif len(abiertos) >= 1 and len(cobrados) == 0:
        semaforo = "AMARILLO_ABIERTO"
        estado_resumen = (
            f"Sí llegó ({len(abiertos)} coincidencia(s)) y sigue ABIERTO (sin cliente asignado todavía)."
        )
    elif len(en_verif) >= 1:
        semaforo = "AMARILLO"
        estado_resumen = f"Sí llegó, pero está marcado en revisión («{en_verif[0]['etiqueta_actual']}»)."
    else:
        semaforo = "AMARILLO"
        estado_resumen = f"Se encontraron {total_encontradas} movimiento(s); revisa el detalle abajo."

    return {
        "llego": llego,
        "semaforo": semaforo,
        "ya_cobrado_alguno": len(cobrados) > 0,
        "posible_duplicado": posible_duplicado,
        "estado_resumen": estado_resumen,
        "total_coincidencias": total_encontradas,
        "mostradas": len(coincidencias_mostradas),
        "truncado": total_encontradas > limite,
        "coincidencias": coincidencias_mostradas,
    }


# =============================================================================
# (d) LECTOR DE CSV GENÉRICO (banco desconocido)
# =============================================================================

_CSV_KW_FECHA = (
    "data/hora", "data hora", "fecha y hora", "fecha/hora", "data lancamento",
    "data movimentacao", "data movimento", "data pagamento", "data transacao",
    "data credito", "data", "fecha", "date", "timestamp", "dia", "dt",
)
_CSV_KW_HORA = ("horario", "hora", "time", "hr")
_CSV_KW_MONTO = (
    "valor (r$)", "valor r$", "valor pix", "valor liquido", "valor bruto",
    "valor credito", "valor", "monto", "importe", "quantia", "amount",
    "credito", "entrada", "recebido",
)
_CSV_EXCLUIR_MONTO = ("saldo", "balance", "tarifa", "taxa", "comissao", "desconto")
_CSV_KW_NOMBRE = (
    "pagador", "remetente", "nome pagador", "nombre pagador", "nome cliente",
    "nombre cliente", "contraparte", "contra parte", "favorecido", "ordenante",
    "titular", "origem", "origen", "cliente", "nome", "nombre", "payer", "sender",
)
_CSV_KW_DESC = (
    "descricao", "descripcion", "historico", "lancamento", "detalhe",
    "detalle", "memo", "observacao", "observacion", "description", "concepto",
)
_CSV_KW_TIPO = ("tipo", "natureza", "d/c", "c/d", "sentido", "operacao", "operacion", "movimento", "deb/cred")
_CSV_KW_ID = ("endtoend", "e2e", "identificador", "autenticacao", "documento", "nr doc", "doc", "fitid", "id transacao", "id_pix", "codigo")


def _decodificar_csv(contenido: bytes) -> Tuple[str, str]:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return contenido.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return contenido.decode("utf-8", errors="replace"), "utf-8-replace"


def _elegir_delimitador_csv(lineas: List[str]) -> str:
    muestra = lineas[:25]
    candidatos = (";", ",", "\t", "|")
    mejor_delim = ";"
    mejor_score = (-1, -1)
    for d in candidatos:
        conteos = [ln.count(d) for ln in muestra if ln.count(d) > 0]
        if not conteos:
            continue
        moda = Counter(conteos).most_common(1)[0]
        score = (moda[1], moda[0])
        if score > mejor_score:
            mejor_score = score
            mejor_delim = d
    return mejor_delim


def _clasificar_columna_csv(encabezados: List[str]) -> Dict[str, Optional[int]]:
    norm = [_norm_ascii_lower(h) for h in encabezados]

    def _buscar(keywords: Tuple[str, ...], excluir: Tuple[str, ...] = (), usados: Optional[set] = None) -> Optional[int]:
        usados = usados or set()
        for kw in keywords:
            for idx, h in enumerate(norm):
                if idx in usados or not h:
                    continue
                if any(ex in h for ex in excluir):
                    continue
                if h == kw:
                    return idx
        for kw in keywords:
            for idx, h in enumerate(norm):
                if idx in usados or not h:
                    continue
                if any(ex in h for ex in excluir):
                    continue
                if len(kw) <= 2:
                    if re.search(rf"\b{re.escape(kw)}\b", h):
                        return idx
                elif kw in h:
                    return idx
        return None

    usados: set = set()
    idx_fecha = _buscar(_CSV_KW_FECHA, excluir=("vencimento", "nascimento"), usados=usados)
    if idx_fecha is not None:
        usados.add(idx_fecha)
    idx_hora = _buscar(_CSV_KW_HORA, usados=usados)
    if idx_hora is not None:
        usados.add(idx_hora)
    idx_monto = _buscar(_CSV_KW_MONTO, excluir=_CSV_EXCLUIR_MONTO, usados=usados)
    if idx_monto is not None:
        usados.add(idx_monto)
    idx_nombre = _buscar(_CSV_KW_NOMBRE, usados=usados)
    if idx_nombre is not None:
        usados.add(idx_nombre)
    idx_desc = _buscar(_CSV_KW_DESC, usados=usados)
    if idx_desc is not None:
        usados.add(idx_desc)
    idx_tipo = _buscar(_CSV_KW_TIPO, usados=usados)
    if idx_tipo is not None:
        usados.add(idx_tipo)
    idx_id = _buscar(_CSV_KW_ID, usados=usados)

    return {
        "fecha": idx_fecha,
        "hora": idx_hora,
        "monto": idx_monto,
        "nombre": idx_nombre,
        "descripcion": idx_desc,
        "tipo": idx_tipo,
        "id": idx_id,
    }


def _parse_fecha_y_hora_csv(val_fecha: str, val_hora: str = "") -> Tuple[Optional[datetime.datetime], Optional[str]]:
    """Parsea fecha y hora de cualquier mes sin aplicar la corrección exclusiva de Excel noviembre."""
    s = (val_fecha or "").strip()
    h = (val_hora or "").strip()
    if not s:
        return None, None

    combinado = f"{s} {h}".strip() if h else s
    dt: Optional[datetime.datetime] = None

    m_iso = re.search(
        r"(\d{4})-(\d{1,2})-(\d{1,2})(?:[\s,T]+(\d{1,2}):(\d{2})(?::(\d{2}))?)?",
        combinado,
    )
    if m_iso:
        y, mo, dd = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
        hh = int(m_iso.group(4) or 0)
        mm = int(m_iso.group(5) or 0)
        ss = int(m_iso.group(6) or 0)
        try:
            dt = datetime.datetime(y, mo, dd, hh, mm, ss)
        except ValueError:
            dt = None

    if dt is None:
        m_dmy = re.search(
            r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})(?:[\s,T]+(\d{1,2}):(\d{2})(?::(\d{2}))?)?",
            combinado,
        )
        if m_dmy:
            dd, mo, yy = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
            if yy < 100:
                yy += 2000
            if mo > 12 and 1 <= dd <= 12:
                dd, mo = mo, dd
            hh = int(m_dmy.group(4) or 0)
            mm = int(m_dmy.group(5) or 0)
            ss = int(m_dmy.group(6) or 0)
            try:
                dt = datetime.datetime(yy, mo, dd, hh, mm, ss)
            except ValueError:
                dt = None

    if dt is None:
        return None, None

    hora_out = _fmt_hora(dt)
    if not hora_out and h:
        m_h = re.search(r"(\d{1,2}:\d{2}(?::\d{2})?)", h)
        hora_out = m_h.group(1) if m_h else None
    return dt, hora_out


def _parse_monto_csv(val: str) -> Optional[float]:
    """Parsea montos en formatos BR/US con prefijos R$, signos, paréntesis contables y sufijos C/D/(+)/(-)."""
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None

    neg = False
    if (
        re.search(r"(?:^\s*(?:R\$\s*)?-|R\$\s*-|-\s*$|\(\s*-\s*\))", s, re.I)
        or re.fullmatch(r"\(\s*(?:R\$\s*)?[\d.,]+\s*\)", s, re.I)
        or re.search(r"[\d.,]\s*D\s*$", s, re.I)
    ):
        neg = True

    s_clean = re.sub(r"\(\s*[+-]\s*\)", "", s)
    s_clean = re.sub(r"[\s()]+", " ", s_clean).strip()
    s_clean = re.sub(r"(?i)(?:R\$|BRL)", "", s_clean).strip()
    s_clean = re.sub(r"(?i)\s*[CD]\s*$", "", s_clean).strip()
    s_clean = s_clean.strip("+- ")

    if not s_clean or not re.search(r"\d", s_clean):
        return None

    etg = _get_etg()
    mv = etg.parse_num_flexible(s_clean)
    if mv is None:
        return None
    val_abs = abs(float(mv))
    return round(-val_abs if neg else val_abs, 2)


def leer_csv_generico(
    contenido: bytes,
    nombre_banco: str = "Banco CSV",
    proponer_clientes: bool = True,
    incluir_zips: bool = False,
) -> Dict[str, Any]:
    """Lector genérico de CSV bancario: detecta delimitador, encabezado y columnas fecha/hora/monto/nombre.
    Si no puede detectar las columnas mínimas (fecha y monto), lo informa con claridad sin inventar."""
    texto, encoding = _decodificar_csv(contenido)
    lineas_no_vacias = [ln for ln in texto.splitlines() if ln.strip()]
    if not lineas_no_vacias:
        return {
            "detectado": False,
            "banco": nombre_banco,
            "error": "El archivo CSV está vacío.",
            "columnas_faltantes": ["fecha", "monto"],
            "encabezados_encontrados": [],
            "mapeo_detectado": {},
            "advertencias": [],
            "vista_previa": [],
            "movimientos": [],
        }

    delimitador = _elegir_delimitador_csv(lineas_no_vacias)
    filas = [
        [c.strip() for c in row]
        for row in csv.reader(io.StringIO("\n".join(lineas_no_vacias)), delimiter=delimitador)
        if any(c.strip() for c in row)
    ]
    if not filas:
        return {
            "detectado": False,
            "banco": nombre_banco,
            "error": "No se pudieron leer filas válidas del archivo CSV.",
            "columnas_faltantes": ["fecha", "monto"],
            "encabezados_encontrados": [],
            "mapeo_detectado": {},
            "advertencias": [],
            "vista_previa": [],
            "movimientos": [],
        }

    mejor_idx_hdr = 0
    mejor_mapeo = _clasificar_columna_csv(filas[0])
    mejor_puntaje = sum(1 for k in ("fecha", "hora", "monto", "nombre", "descripcion") if mejor_mapeo[k] is not None)

    for i in range(min(15, len(filas))):
        mp = _clasificar_columna_csv(filas[i])
        pts = (
            (3 if mp["fecha"] is not None else 0)
            + (3 if mp["monto"] is not None else 0)
            + (2 if mp["nombre"] is not None else 0)
            + (1 if mp["hora"] is not None else 0)
            + (1 if mp["descripcion"] is not None else 0)
        )
        if pts > mejor_puntaje:
            mejor_puntaje = pts
            mejor_idx_hdr = i
            mejor_mapeo = mp

    encabezados = filas[mejor_idx_hdr]
    mapeo_nombres = {
        k: (encabezados[v] if v is not None and v < len(encabezados) else None)
        for k, v in mejor_mapeo.items()
    }

    faltantes = [c for c in ("fecha", "monto") if mejor_mapeo[c] is None]
    if faltantes:
        nombres_bonitos = {"fecha": "fecha", "monto": "monto o valor"}
        lista_txt = " y ".join(nombres_bonitos[c] for c in faltantes)
        return {
            "detectado": False,
            "banco": nombre_banco,
            "codificacion": encoding,
            "delimitador": delimitador,
            "fila_encabezado": mejor_idx_hdr + 1,
            "error": (
                f"No pude detectar las columnas de {lista_txt} en los encabezados del archivo CSV. "
                "Revisa que el archivo tenga una fila de títulos (por ejemplo: Fecha, Hora, Pagador, Valor)."
            ),
            "columnas_faltantes": faltantes,
            "encabezados_encontrados": encabezados,
            "mapeo_detectado": mapeo_nombres,
            "advertencias": [],
            "vista_previa": filas[:5],
            "movimientos": [],
        }

    advertencias: List[str] = []
    if mejor_mapeo["nombre"] is None and mejor_mapeo["descripcion"] is None:
        advertencias.append("No se detectó columna de nombre del pagador ni descripción; solo se leyeron fecha y monto.")
    elif mejor_mapeo["nombre"] is None:
        advertencias.append("No se detectó una columna exclusiva de nombre; se usará la columna de descripción.")

    etg = _get_etg()
    ctx_bass = _cargar_contexto_bass(incluir_zips=incluir_zips) if proponer_clientes else None

    movimientos: List[Dict[str, Any]] = []
    salidas_o_ignoradas = 0
    tiene_alguna_hora = False

    for num_fila, row in enumerate(filas[mejor_idx_hdr + 1:], start=mejor_idx_hdr + 2):
        idx_f = mejor_mapeo["fecha"]
        idx_m = mejor_mapeo["monto"]
        if idx_f is None or idx_m is None or len(row) <= max(idx_f, idx_m):
            salidas_o_ignoradas += 1
            continue

        if mejor_mapeo["tipo"] is not None and mejor_mapeo["tipo"] < len(row):
            t_val = _norm_ascii_lower(row[mejor_mapeo["tipo"]])
            if t_val in ("d", "deb", "debito", "saida", "salida", "tarifa", "enviado") or any(
                k in t_val for k in ("saida", "debito", "tarifa", "enviado", "estorno")
            ):
                salidas_o_ignoradas += 1
                continue

        val_hora = row[mejor_mapeo["hora"]] if (mejor_mapeo["hora"] is not None and mejor_mapeo["hora"] < len(row)) else ""
        dt, hora_str = _parse_fecha_y_hora_csv(row[idx_f], val_hora)
        monto = _parse_monto_csv(row[idx_m])

        if dt is None or monto is None or monto <= 0:
            salidas_o_ignoradas += 1
            continue

        if hora_str:
            tiene_alguna_hora = True

        nombre_val = row[mejor_mapeo["nombre"]] if (mejor_mapeo["nombre"] is not None and mejor_mapeo["nombre"] < len(row)) else ""
        desc_val = row[mejor_mapeo["descripcion"]] if (mejor_mapeo["descripcion"] is not None and mejor_mapeo["descripcion"] < len(row)) else ""
        id_val = row[mejor_mapeo["id"]] if (mejor_mapeo["id"] is not None and mejor_mapeo["id"] < len(row)) else None
        pagador = nombre_val or desc_val

        prop = {
            "cliente_propuesto": None,
            "seguridad": "SIN_PROPUESTA",
            "es_dudoso": True,
            "motivo": "Sin propuesta automática.",
            "candidatos": [],
        }
        if ctx_bass is not None and pagador and not etg.es_pagador_excluido(pagador):
            pix_sim = {
                "dia_archivo": 99,
                "pagador_norm": etg.norm_texto(pagador),
                "dt": dt,
                "monto": monto,
            }
            prop = _evaluar_propuesta_pix(pix_sim, ctx_bass["ev_por_dia"], {99: ctx_bass["hist_completo"]})

        movimientos.append({
            "fila": num_fila,
            "fecha": _fmt_fecha(dt),
            "hora": hora_str,
            "monto": monto,
            "pagador": pagador,
            "descripcion": desc_val,
            "id_transaccion": id_val,
            "estado_cobro": "ABIERTO",
            "cliente_propuesto": prop["cliente_propuesto"],
            "seguridad": prop["seguridad"],
            "es_dudoso": prop["es_dudoso"],
            "motivo": prop["motivo"],
            "candidatos": prop["candidatos"],
        })

    if mejor_mapeo["hora"] is None and not tiene_alguna_hora:
        advertencias.append("No se detectó columna de hora (ni hora dentro de la fecha).")

    return {
        "detectado": True,
        "banco": nombre_banco,
        "codificacion": encoding,
        "delimitador": delimitador,
        "fila_encabezado": mejor_idx_hdr + 1,
        "encabezados_encontrados": encabezados,
        "mapeo_detectado": mapeo_nombres,
        "advertencias": advertencias,
        "total_filas_leidas": len(filas) - (mejor_idx_hdr + 1),
        "entradas_validas": len(movimientos),
        "salidas_o_ignoradas": salidas_o_ignoradas,
        "resumen": _resumen_items_propuestos(movimientos),
        "movimientos": movimientos,
    }


# =============================================================================
# Reuso de cruce_cliente.py vía subprocess (conectado a /api/pix/cruzar-hoja)
# =============================================================================


def ejecutar_cruce_cliente(
    patron_etiqueta: str,
    ruta_hoja: str,
    archivos_drive: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Ejecuta RONALD/_analisis/cruce_cliente.py vía subprocess y devuelve el cruce estructurado."""
    script = (obtener_analisis_dir() / "cruce_cliente.py").resolve()
    if not script.is_file():
        raise FileNotFoundError(f"No se encontró cruce_cliente.py en {script}")

    ronald_root = obtener_ronald_dir().resolve()
    hoja_cand = Path(ruta_hoja)
    hoja_path = (hoja_cand if hoja_cand.is_absolute() else (ronald_root / hoja_cand)).resolve()
    if not hoja_path.is_relative_to(ronald_root):
        raise PermissionError("La hoja de cliente debe ubicarse dentro de la carpeta RONALD/.")
    if not hoja_path.is_file():
        raise FileNotFoundError(f"No se encontró la hoja de cliente: {hoja_path.name}")

    cmd = [sys.executable, str(script), patron_etiqueta, str(hoja_path)]
    if archivos_drive:
        for arch in archivos_drive:
            a_cand = Path(arch)
            a_path = (a_cand if a_cand.is_absolute() else (ronald_root / a_cand)).resolve()
            if not a_path.is_relative_to(ronald_root):
                raise PermissionError("Los archivos del Drive deben ubicarse dentro de la carpeta RONALD/.")
            cmd.append(str(a_path))

    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"cruce_cliente.py falló: {proc.stderr.strip() or proc.stdout.strip()}")

    lineas = proc.stdout.splitlines()
    en_hoja_no_drive: List[float] = []
    en_drive_no_hoja: List[float] = []
    for ln in lineas:
        if ln.startswith("en hoja y no en Drive:"):
            m = re.search(r"en hoja y no en Drive:\s*(\[.*?\])\s*\|\s*en Drive y no en hoja:\s*(\[.*?\])", ln)
            if m:
                try:
                    en_hoja_no_drive = list(ast.literal_eval(m.group(1)))
                    en_drive_no_hoja = list(ast.literal_eval(m.group(2)))
                except Exception:
                    pass

    return {
        "ok": True,
        "patron": patron_etiqueta,
        "hoja": hoja_path.name,
        "en_hoja_no_drive": en_hoja_no_drive,
        "en_drive_no_hoja": en_drive_no_hoja,
        "cuadra_exacto": len(en_hoja_no_drive) == 0 and len(en_drive_no_hoja) == 0,
        "salida": lineas,
    }


# =============================================================================
# Modelos Pydantic y endpoints FastAPI (/api/pix/)
# =============================================================================


class BBTablaPegadaRequest(BaseModel):
    texto: str = Field(..., min_length=1)
    fecha_defecto: Optional[str] = None
    incluir_zips: bool = False


class BBDepositoExtensionItem(BaseModel):
    banco: Optional[str] = "Banco do Brasil"
    fecha: str
    hora: Optional[str] = None
    monto: float = Field(gt=0)
    descripcion: str = ""
    id_transaccion_pix: Optional[str] = None
    tipo: Optional[str] = "DEPOSITO"


class BBExtensionRequest(BaseModel):
    banco: str = "Banco do Brasil"
    depositos: List[BBDepositoExtensionItem]
    incluir_zips: bool = False


class CSVTextoRequest(BaseModel):
    contenido: str = Field(..., min_length=1)
    nombre_banco: str = "Banco CSV"
    proponer_clientes: bool = True


class CruceHojaRequest(BaseModel):
    patron_etiqueta: str = Field(..., min_length=1)
    ruta_hoja: str = Field(..., min_length=1)
    archivos_drive: Optional[List[str]] = None


@router.get("/resumen")
def endpoint_resumen():
    """Resumen general de datos disponibles para la pantalla de Conferencia."""
    ctx_bass = _cargar_contexto_bass(incluir_zips=False)
    ctx_ab = _cargar_contexto_abiertos()
    etg = _get_etg()
    return {
        "dias_disponibles": ctx_bass["stats_bass"]["dias_disponibles"],
        "fechas_disponibles": ctx_bass["fechas_disponibles"],
        "archivos_bass": ctx_bass["stats_bass"]["archivos_leidos"],
        "total_pix_mes": len(ctx_bass["registros"]),
        "total_depositos_bb": len(ctx_ab["bb_all"]),
        "total_abiertos_pix": len(ctx_ab["abiertos_pix"]),
        "total_abiertos_bb": len(ctx_ab["ab_bb"]),
        "envios_extension_bb": len(_ULTIMOS_EXT_BB),
        "clientes_con_chat": list(etg.CLIENTES_8),
    }


@router.get("/dia/{dia}")
def endpoint_pix_dia(
    dia: str,
    cuenta: Optional[str] = Query(default=None),
    solo_dudosos: bool = Query(default=False),
    solo_sin_etiqueta: bool = Query(default=False),
    incluir_zips: bool = Query(default=True),
):
    """Lista los Pix del Bass de un día o fecha con cliente propuesto y nivel de seguridad."""
    try:
        return proponer_clientes_dia(
            dia,
            incluir_zips=incluir_zips,
            cuenta=cuenta,
            solo_dudosos=solo_dudosos,
            solo_sin_etiqueta=solo_sin_etiqueta,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except DiaNoEncontradoError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/bass/subir")
async def endpoint_subir_bass(
    archivo: UploadFile = File(...),
    dia: Optional[str] = Form(default=None),
    incluir_zips: bool = Form(default=True),
):
    """Lee un archivo Excel en formato Bass dd-mm.xlsx y propone el cliente de cada Pix."""
    nombre = Path(archivo.filename or "bass.xlsx").name
    if not nombre.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="El archivo debe ser un Excel (.xlsx) con formato Bass.")
    contenido = await archivo.read()
    if not contenido:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    dia_num, _, _ = _parse_dia_param(dia)
    try:
        registros = leer_bass_excel_bytes(contenido, nombre_archivo=nombre, dia_forzado=dia_num)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"No se pudo leer el archivo Bass: {e}")

    if not registros:
        raise HTTPException(
            status_code=400,
            detail="No se encontraron filas válidas de Pix en el archivo (pestañas esperadas: nexus, nrk, brito mt, arven, bass).",
        )

    res = proponer_clientes_lista_pix(
        registros,
        incluir_zips=incluir_zips,
        usar_historial_causal=False,
    )
    res["dia"] = registros[0]["dia_archivo"]
    return res


@router.get("/buscar")
def endpoint_buscar_pix(
    monto: Optional[float] = Query(default=None),
    hora: Optional[str] = Query(default=None),
    pagador: Optional[str] = Query(default=None),
    fecha: Optional[str] = Query(default=None),
    tolerancia_monto: float = Query(default=0.05, ge=0.0, le=10.0),
    ventana_min: int = Query(default=120, ge=5, le=1440),
    fuente: str = Query(default="todos"),
):
    """Consulta rápida para Conferencia: ¿ya llegó este Pix? ¿ya se cobró?"""
    try:
        return buscar_pix_conferencia(
            monto=monto,
            hora=hora,
            pagador=pagador,
            fecha=fecha,
            tolerancia_monto=tolerancia_monto,
            ventana_min=ventana_min,
            fuente=fuente,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/bb")
def endpoint_bb_drive(
    fecha: Optional[str] = Query(default=None),
    solo_sin_etiqueta: bool = Query(default=False),
    solo_dudosos: bool = Query(default=False),
):
    """Lee el extracto del Banco do Brasil del Drive y propone cliente por depósito."""
    return obtener_extracto_bb_drive(
        fecha=fecha,
        solo_sin_etiqueta=solo_sin_etiqueta,
        solo_dudosos=solo_dudosos,
    )


@router.post("/bb/pegar")
def endpoint_bb_pegar(payload: BBTablaPegadaRequest):
    """Lee una tabla pegada del Banco do Brasil y propone cliente por depósito."""
    filas, ignoradas = parsear_tabla_pegada_bb(payload.texto, fecha_defecto=payload.fecha_defecto)
    res = analizar_depositos_bb(filas, incluir_zips=payload.incluir_zips, origen="TABLA_PEGADA_BB")
    res["lineas_ignoradas"] = ignoradas
    return res


@router.post("/bb/extension")
def endpoint_bb_extension(payload: BBExtensionRequest):
    """Recibe depósitos enviados por la extensión del navegador, propone cliente y los deja visibles para la pantalla."""
    filas = [
        {
            "fila": i,
            "fecha": d.fecha,
            "hora": d.hora,
            "doc_id": d.id_transaccion_pix,
            "desc": d.descripcion,
            "monto": round(float(d.monto), 2),
            "etiqueta": "",
        }
        for i, d in enumerate(payload.depositos, 1)
    ]
    res = analizar_depositos_bb(
        filas,
        incluir_zips=payload.incluir_zips,
        origen="EXTENSION_NAVEGADOR",
        cuenta=payload.banco,
    )
    res["recibido_en"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _ULTIMOS_EXT_BB.insert(0, res)
    del _ULTIMOS_EXT_BB[_MAX_HISTORIAL_EXT_BB:]
    return res


@router.get("/bb/extension/ultimos")
def endpoint_bb_extension_ultimos():
    """Devuelve el último lote enviado por la extensión del navegador para mostrarlo en pantalla."""
    if not _ULTIMOS_EXT_BB:
        return {
            "tiene_envios": False,
            "total_envios": 0,
            "ultimo": None,
        }
    return {
        "tiene_envios": True,
        "total_envios": len(_ULTIMOS_EXT_BB),
        "ultimo": _ULTIMOS_EXT_BB[0],
    }


@router.get("/abiertos")
def endpoint_abiertos(
    tipo: str = Query(default="todos"),
    dia: Optional[str] = Query(default=None),
    solo_pendientes: bool = Query(default=False),
    solo_con_sugerencia: bool = Query(default=False),
):
    """Lista los abiertos (Pix y BB) y opcionalmente los sin etiqueta de un día, marcando posibles clientes."""
    try:
        return armar_abiertos(
            tipo=tipo,
            dia=dia,
            solo_pendientes=solo_pendientes,
            solo_con_sugerencia=solo_con_sugerencia,
        )
    except (ValueError, DiaNoEncontradoError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/csv/leer")
async def endpoint_csv_leer(
    archivo: UploadFile = File(...),
    nombre_banco: str = Form(default="Banco CSV"),
    proponer_clientes: bool = Form(default=True),
):
    """Lector genérico de CSV bancario: detecta columnas fecha/hora/monto/nombre o avisa si no puede."""
    contenido = await archivo.read()
    return leer_csv_generico(
        contenido,
        nombre_banco=nombre_banco,
        proponer_clientes=proponer_clientes,
    )


@router.post("/csv/texto")
def endpoint_csv_texto(payload: CSVTextoRequest):
    """Variante del lector genérico de CSV recibiendo texto pegado."""
    return leer_csv_generico(
        payload.contenido.encode("utf-8"),
        nombre_banco=payload.nombre_banco,
        proponer_clientes=payload.proponer_clientes,
    )


class ConferenciaListaRequest(BaseModel):
    texto: str = Field(..., min_length=1)
    fecha_defecto: Optional[str] = None
    proponer_clientes: bool = True


@router.post("/conferencia/leer")
def endpoint_conferencia_leer(payload: ConferenciaListaRequest):
    """Lee una lista de Conferencia (Romer/Nicol), detecta marcas «x» (NO ENTRÓ), «2» (DUPLICADO) y «POR CONFIRMAR»."""
    return leer_lista_conferencia(
        payload.texto,
        fecha_defecto=payload.fecha_defecto,
        proponer_clientes=payload.proponer_clientes,
    )


@router.post("/cruzar-hoja")
def endpoint_cruzar_hoja(payload: CruceHojaRequest):
    """Cruza los reales de una hoja de cliente con los archivos del Drive reusando cruce_cliente.py."""
    try:
        return ejecutar_cruce_cliente(
            patron_etiqueta=payload.patron_etiqueta,
            ruta_hoja=payload.ruta_hoja,
            archivos_drive=payload.archivos_drive,
        )
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

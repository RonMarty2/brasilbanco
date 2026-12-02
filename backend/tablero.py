"""
Tablero del Jefe (App 5) — Resumen diario de cierres por grupo.

Junta por día los archivos JSON que dejan las demás aplicaciones en:
    <RAIZ>/SAAS/salidas/<aaaa-mm-dd>/cierre/*.json

Donde <RAIZ> es la variable de entorno BRASILBANCO_RAIZ o la carpeta padre de backend/.
Solo lee archivos locales y arma el resumen; nunca envía mensajes, paga ni entra a bancos.

===========================================================================
FORMATO JSON ESPERADO POR ARCHIVO (una línea por campo)
===========================================================================
- fecha (str, AAAA-MM-DD): fecha de operación a la que corresponde el cierre del grupo.
- grupo (str): nombre del grupo de WhatsApp o cliente.
- tipo_planilla (str, opcional): tipo de hoja generada ("CAIXA" o "HOJA_CLIENTE").
- estado (str): estado actual del grupo ("CERRADO", "EN_REVISION", "ABIERTO" o "CON_ALERTA").
- cerrado (bool): true si la caja del grupo ya cerró; false si sigue pendiente.
- moneda (str, opcional): moneda del saldo final (por defecto "Bs").
- saldo_final (float): saldo del grupo (> 0 a favor de la empresa, < 0 en contra, 0 cuadrado).
- total_reales (float, opcional): suma de reales (R$) recibidos del grupo en el día.
- total_bolivianos (float, opcional): suma de bolivianos (Bs) pagados al grupo en el día.
- movimientos (int, opcional): cantidad de operaciones o comprobantes del grupo en el día.
- dudas (list[str] | int): lista de puntos "POR CONFIRMAR" o cantidad entera de dudas.
- comprobantes_repetidos (list[dict | str] | int): avisos de comprobante repetido detectados.
- responsable (str, opcional): persona que armó o revisó la caja del grupo.
- actualizado_en (str, opcional): hora o fecha-hora de última actualización (ISO 8601 o HH:MM).
- es_ejemplo (bool, opcional): true solo en archivos inventados de prueba; omitir en uso real.
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException, Query

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


FECHA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PRIORIDAD_SEMAFORO = {
    "rojo": 0,
    "amarillo": 1,
    "verde": 2,
}

router = APIRouter(prefix="/api/jefe", tags=["Tablero del Jefe"])


def obtener_raiz_proyecto() -> Path:
    """Devuelve la raíz del proyecto desde BRASILBANCO_RAIZ o la carpeta padre de backend/."""
    raiz_env = os.getenv("BRASILBANCO_RAIZ", "").strip()
    if raiz_env:
        return Path(raiz_env).resolve()
    return Path(__file__).resolve().parent.parent


def hoy_negocio() -> str:
    """Devuelve la fecha actual de negocio (AAAA-MM-DD) usando TIMEZONE o hora local."""
    tz_name = os.getenv("TIMEZONE", "America/La_Paz")
    if ZoneInfo is not None:
        try:
            return datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m-%d")
        except Exception:
            pass
    return datetime.now().strftime("%Y-%m-%d")


def validar_fecha(fecha: Optional[str]) -> str:
    """Valida el formato AAAA-MM-DD y devuelve la fecha (o hoy si viene vacía)."""
    if not fecha:
        return hoy_negocio()
    fecha_limpia = fecha.strip()
    if not FECHA_RE.match(fecha_limpia):
        raise ValueError("Fecha inválida. Usa el formato AAAA-MM-DD.")
    try:
        datetime.strptime(fecha_limpia, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("Fecha inválida. Usa el formato AAAA-MM-DD.") from exc
    return fecha_limpia


def ruta_cierre_dia(fecha: str, raiz: Optional[Path] = None) -> Path:
    """Devuelve la carpeta SAAS/salidas/<aaaa-mm-dd>/cierre para la fecha dada."""
    fecha_ok = validar_fecha(fecha)
    base = Path(raiz).resolve() if raiz is not None else obtener_raiz_proyecto()
    return base / "SAAS" / "salidas" / fecha_ok / "cierre"


def _a_float(valor: Any, default: float = 0.0) -> float:
    """Convierte números o cadenas numéricas (con punto o coma decimal) a float."""
    if valor is None or isinstance(valor, bool):
        return default
    if isinstance(valor, (int, float)):
        return float(valor)
    if isinstance(valor, str):
        texto = valor.strip().replace(" ", "")
        if not texto:
            return default
        if "," in texto and "." in texto:
            if texto.rfind(",") > texto.rfind("."):
                texto = texto.replace(".", "").replace(",", ".")
            else:
                texto = texto.replace(",", "")
        elif "," in texto:
            texto = texto.replace(",", ".")
        try:
            return float(texto)
        except ValueError:
            return default
    return default


def _a_int(valor: Any, default: Optional[int] = None) -> Optional[int]:
    """Convierte un valor a entero no negativo si es posible."""
    if valor is None or isinstance(valor, bool):
        return default
    if isinstance(valor, int):
        return max(0, valor)
    if isinstance(valor, float):
        return max(0, int(valor))
    if isinstance(valor, str) and valor.strip().isdigit():
        return max(0, int(valor.strip()))
    return default


def _normalizar_dudas(dudas_raw: Any) -> Tuple[int, List[str]]:
    """Extrae cantidad y lista legible de dudas a partir de lista o entero."""
    if isinstance(dudas_raw, list):
        lista = []
        for item in dudas_raw:
            if isinstance(item, dict):
                texto = (
                    item.get("detalle")
                    or item.get("descripcion")
                    or item.get("mensaje")
                    or json.dumps(item, ensure_ascii=False)
                )
                lista.append(str(texto).strip())
            elif item is not None and str(item).strip():
                lista.append(str(item).strip())
        return len(lista), lista
    if isinstance(dudas_raw, (int, float)) and not isinstance(dudas_raw, bool):
        return max(0, int(dudas_raw)), []
    return 0, []


def _normalizar_repetidos(
    rep_raw: Any,
    grupo: str,
    archivo: str,
    moneda_default: str = "R$",
) -> Tuple[int, List[Dict[str, Any]]]:
    """Normaliza avisos de comprobantes repetidos a una lista uniforme de diccionarios."""
    avisos: List[Dict[str, Any]] = []
    if isinstance(rep_raw, list):
        for idx, item in enumerate(rep_raw, start=1):
            if isinstance(item, dict):
                monto_val = item.get("monto")
                avisos.append(
                    {
                        "grupo": grupo,
                        "archivo": archivo,
                        "id_comprobante": str(
                            item.get("id_comprobante")
                            or item.get("id")
                            or item.get("codigo")
                            or f"REP-{idx}"
                        ),
                        "monto": round(_a_float(monto_val, 0.0), 2) if monto_val is not None else None,
                        "moneda": str(item.get("moneda") or moneda_default),
                        "detalle": str(
                            item.get("detalle")
                            or item.get("motivo")
                            or item.get("descripcion")
                            or "Comprobante repetido detectado"
                        ),
                    }
                )
            elif item is not None and str(item).strip():
                avisos.append(
                    {
                        "grupo": grupo,
                        "archivo": archivo,
                        "id_comprobante": f"REP-{idx}",
                        "monto": None,
                        "moneda": moneda_default,
                        "detalle": str(item).strip(),
                    }
                )
        return len(avisos), avisos

    if isinstance(rep_raw, (int, float)) and not isinstance(rep_raw, bool):
        cantidad = max(0, int(rep_raw))
        for idx in range(1, cantidad + 1):
            avisos.append(
                {
                    "grupo": grupo,
                    "archivo": archivo,
                    "id_comprobante": f"REP-{idx}",
                    "monto": None,
                    "moneda": moneda_default,
                    "detalle": "Comprobante repetido reportado en el cierre",
                }
            )
        return cantidad, avisos

    return 0, []


def _calcular_semaforo(
    cerrado: bool,
    estado: str,
    cantidad_dudas: int,
    cantidad_repetidos: int,
) -> Tuple[str, str]:
    """Determina el color del semáforo y su etiqueta legible para el grupo."""
    estado_norm = (estado or "").strip().upper()
    if cantidad_repetidos > 0 or estado_norm in ("CON_ALERTA", "ALERTA", "ERROR"):
        return "rojo", "Con alerta"
    if not cerrado or cantidad_dudas > 0 or estado_norm in ("EN_REVISION", "PENDIENTE", "ABIERTO"):
        return "amarillo", "Por revisar"
    return "verde", "Cerrado"


def _normalizar_grupo(datos: Dict[str, Any], archivo: str, fecha_esperada: str) -> Dict[str, Any]:
    """Convierte el JSON de cierre de un grupo al formato uniforme del tablero."""
    grupo_nombre = str(datos.get("grupo") or Path(archivo).stem).strip()
    estado_raw = str(datos.get("estado") or "").strip().upper()
    cerrado_raw = datos.get("cerrado")
    if isinstance(cerrado_raw, bool):
        cerrado = cerrado_raw
    else:
        cerrado = estado_raw == "CERRADO"

    if not estado_raw:
        estado_raw = "CERRADO" if cerrado else "ABIERTO"

    moneda = str(datos.get("moneda") or "Bs").strip() or "Bs"
    saldo_final = round(_a_float(datos.get("saldo_final"), 0.0), 2)
    saldo_a_favor = round(saldo_final, 2) if saldo_final > 0 else 0.0
    saldo_en_contra = round(abs(saldo_final), 2) if saldo_final < 0 else 0.0
    if saldo_final > 0:
        sentido_saldo = "a_favor"
    elif saldo_final < 0:
        sentido_saldo = "en_contra"
    else:
        sentido_saldo = "cuadrado"

    total_reales = round(_a_float(datos.get("total_reales"), 0.0), 2)
    total_bolivianos = round(_a_float(datos.get("total_bolivianos"), 0.0), 2)
    movimientos_raw = _a_int(datos.get("movimientos"), default=None)

    cantidad_dudas, dudas_lista = _normalizar_dudas(datos.get("dudas"))
    cantidad_repetidos, avisos_repetidos = _normalizar_repetidos(
        datos.get("comprobantes_repetidos"),
        grupo=grupo_nombre,
        archivo=archivo,
    )

    semaforo, semaforo_texto = _calcular_semaforo(
        cerrado=cerrado,
        estado=estado_raw,
        cantidad_dudas=cantidad_dudas,
        cantidad_repetidos=cantidad_repetidos,
    )

    if movimientos_raw is not None:
        tiene_movimiento = (
            movimientos_raw > 0
            or total_reales > 0
            or total_bolivianos > 0
            or saldo_final != 0.0
        )
        movimientos = movimientos_raw
    else:
        tiene_movimiento = True
        movimientos = 0

    return {
        "archivo": archivo,
        "fecha": str(datos.get("fecha") or fecha_esperada),
        "grupo": grupo_nombre,
        "tipo_planilla": str(datos.get("tipo_planilla") or "SIN_DEFINIR"),
        "estado": estado_raw,
        "cerrado": cerrado,
        "semaforo": semaforo,
        "semaforo_texto": semaforo_texto,
        "moneda": moneda,
        "saldo_final": saldo_final,
        "saldo_a_favor": saldo_a_favor,
        "saldo_en_contra": saldo_en_contra,
        "sentido_saldo": sentido_saldo,
        "total_reales": total_reales,
        "total_bolivianos": total_bolivianos,
        "movimientos": movimientos,
        "tiene_movimiento": tiene_movimiento,
        "cantidad_dudas": cantidad_dudas,
        "dudas": dudas_lista,
        "cantidad_repetidos": cantidad_repetidos,
        "avisos_repetidos": avisos_repetidos,
        "responsable": str(datos.get("responsable") or ""),
        "actualizado_en": str(datos.get("actualizado_en") or ""),
        "es_ejemplo": bool(datos.get("es_ejemplo", False)),
    }


def _resumen_vacio(fecha: str, carpeta_existe: bool) -> Dict[str, Any]:
    """Estructura estándar cuando no hay cierres para la fecha consultada."""
    return {
        "fecha": fecha,
        "carpeta_existe": carpeta_existe,
        "vacio": True,
        "moneda": "Bs",
        "totales": {
            "total_grupos": 0,
            "grupos_con_movimiento": 0,
            "grupos_cerrados": 0,
            "grupos_pendientes": 0,
            "saldo_a_favor_total": 0.0,
            "saldo_en_contra_total": 0.0,
            "saldo_neto_total": 0.0,
            "total_reales": 0.0,
            "total_bolivianos": 0.0,
            "total_dudas": 0,
            "total_comprobantes_repetidos": 0,
            "semaforo": {"verde": 0, "amarillo": 0, "rojo": 0},
        },
        "grupos": [],
        "avisos_repetidos": [],
        "archivos_con_error": [],
    }


def obtener_resumen_dia(fecha: Optional[str] = None, raiz: Optional[Path] = None) -> Dict[str, Any]:
    """Lee todos los cierres JSON de un día y calcula totales, semáforo y alertas."""
    fecha_ok = validar_fecha(fecha)
    carpeta = ruta_cierre_dia(fecha_ok, raiz=raiz)

    if not carpeta.exists() or not carpeta.is_dir():
        return _resumen_vacio(fecha_ok, carpeta_existe=False)

    archivos_json = sorted(carpeta.glob("*.json"))
    if not archivos_json:
        return _resumen_vacio(fecha_ok, carpeta_existe=True)

    grupos: List[Dict[str, Any]] = []
    avisos_repetidos_dia: List[Dict[str, Any]] = []
    archivos_con_error: List[Dict[str, str]] = []

    for ruta_archivo in archivos_json:
        try:
            contenido = json.loads(ruta_archivo.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            archivos_con_error.append(
                {
                    "archivo": ruta_archivo.name,
                    "detalle": f"No se pudo leer el archivo ({exc.__class__.__name__})",
                }
            )
            continue

        if not isinstance(contenido, dict):
            archivos_con_error.append(
                {
                    "archivo": ruta_archivo.name,
                    "detalle": "El archivo no contiene un registro de cierre válido",
                }
            )
            continue

        grupo_info = _normalizar_grupo(contenido, ruta_archivo.name, fecha_ok)
        grupos.append(grupo_info)
        avisos_repetidos_dia.extend(grupo_info["avisos_repetidos"])

    grupos.sort(key=lambda g: (PRIORIDAD_SEMAFORO.get(g["semaforo"], 9), g["grupo"].lower()))

    conteo_semaforo = {"verde": 0, "amarillo": 0, "rojo": 0}
    for g in grupos:
        color = g["semaforo"]
        if color in conteo_semaforo:
            conteo_semaforo[color] += 1

    saldo_a_favor_total = round(sum(g["saldo_a_favor"] for g in grupos), 2)
    saldo_en_contra_total = round(sum(g["saldo_en_contra"] for g in grupos), 2)
    saldo_neto_total = round(sum(g["saldo_final"] for g in grupos), 2)
    total_reales = round(sum(g["total_reales"] for g in grupos), 2)
    total_bolivianos = round(sum(g["total_bolivianos"] for g in grupos), 2)
    grupos_con_movimiento = sum(1 for g in grupos if g["tiene_movimiento"])
    grupos_cerrados = sum(1 for g in grupos if g["cerrado"])
    grupos_pendientes = len(grupos) - grupos_cerrados
    total_dudas = sum(g["cantidad_dudas"] for g in grupos)
    total_repetidos = sum(g["cantidad_repetidos"] for g in grupos)

    return {
        "fecha": fecha_ok,
        "carpeta_existe": True,
        "vacio": len(grupos) == 0,
        "moneda": "Bs",
        "totales": {
            "total_grupos": len(grupos),
            "grupos_con_movimiento": grupos_con_movimiento,
            "grupos_cerrados": grupos_cerrados,
            "grupos_pendientes": grupos_pendientes,
            "saldo_a_favor_total": saldo_a_favor_total,
            "saldo_en_contra_total": saldo_en_contra_total,
            "saldo_neto_total": saldo_neto_total,
            "total_reales": total_reales,
            "total_bolivianos": total_bolivianos,
            "total_dudas": total_dudas,
            "total_comprobantes_repetidos": total_repetidos,
            "semaforo": conteo_semaforo,
        },
        "grupos": grupos,
        "avisos_repetidos": avisos_repetidos_dia,
        "archivos_con_error": archivos_con_error,
    }


def listar_dias_disponibles(raiz: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Lista los días con carpeta SAAS/salidas/<aaaa-mm-dd>/cierre disponibles (más reciente primero)."""
    base = Path(raiz).resolve() if raiz is not None else obtener_raiz_proyecto()
    salidas_dir = base / "SAAS" / "salidas"
    if not salidas_dir.exists() or not salidas_dir.is_dir():
        return []

    dias: List[Dict[str, Any]] = []
    for entrada in sorted(salidas_dir.iterdir(), reverse=True):
        if not entrada.is_dir() or not FECHA_RE.match(entrada.name):
            continue
        cierre_dir = entrada / "cierre"
        if cierre_dir.exists() and cierre_dir.is_dir():
            cantidad = len(list(cierre_dir.glob("*.json")))
            if cantidad > 0:
                dias.append({"fecha": entrada.name, "grupos": cantidad})
    return dias


def obtener_detalle_grupo(
    grupo: str,
    fecha: Optional[str] = None,
    raiz: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Busca un grupo específico dentro del resumen del día (sin distinguir mayúsculas)."""
    resumen = obtener_resumen_dia(fecha=fecha, raiz=raiz)
    objetivo = grupo.strip().lower()
    for item in resumen["grupos"]:
        if item["grupo"].strip().lower() == objetivo:
            return item
    return None


# ---------------------------------------------------------------------------
# ENDPOINTS FASTAPI (/api/jefe/)
# ---------------------------------------------------------------------------
@router.get("/resumen")
def resumen_del_dia(
    fecha: Optional[str] = Query(default=None, description="Fecha en formato AAAA-MM-DD"),
) -> Dict[str, Any]:
    """Devuelve el tablero completo de un día (si no existe la carpeta, responde vacío)."""
    try:
        return obtener_resumen_dia(fecha=fecha)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/dias")
def dias_con_cierres() -> Dict[str, Any]:
    """Lista las fechas que ya tienen cierres guardados para facilitar el filtro por día."""
    return {"dias": listar_dias_disponibles()}


@router.get("/grupos/{grupo}")
def detalle_grupo(
    grupo: str,
    fecha: Optional[str] = Query(default=None, description="Fecha en formato AAAA-MM-DD"),
) -> Dict[str, Any]:
    """Devuelve el detalle de un grupo específico en el día indicado."""
    try:
        resultado = obtener_detalle_grupo(grupo=grupo, fecha=fecha)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not resultado:
        raise HTTPException(status_code=404, detail="No se encontró ese grupo en el día elegido.")
    return resultado

# -*- coding: utf-8 -*-
"""Lector incremental de WhatsApp Web OFICIAL (SOLO LEER) para NC Vargas.

Reglas de seguridad (NO negociables):
- Abre https://web.whatsapp.com en una ventana PROPIA de Chromium con perfil
  persistente en C:\\Users\\lmigu\\brasil_fotos_local\\wa_perfil\\ (NO toca el
  Chrome de Ronald ni su perfil, ni el celular por adb).
- SOLO LEER: nunca escribe texto, nunca envía, nunca responde, nunca reacciona,
  nunca borra, nunca marca nada a propósito. Nunca interactúa con <footer>.
- Ritmo humano: pausas aleatorias de varios segundos entre chats (sin ráfagas).
- Incremental: guarda en wa_vivo\\<GRUPO>\\mensajes.jsonl solo lo nuevo desde
  el último id guardado en wa_vivo\\estado.json. Descarga imágenes y PDFs a
  wa_vivo\\<GRUPO>\\<dd-mm>\\media\\<hora>_<id>.<ext>.

Uso:
  python lector_wa.py --una-vuelta
  python lector_wa.py --vigilar 5
  python lector_wa.py --una-vuelta --esperar-qr 20
"""

from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
import mimetypes
import os
import random
import re
import signal
import sys
import time
from pathlib import Path
from typing import Any

# Asegurar import local sin depender del cwd
AQUI = Path(__file__).resolve().parent
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

from comun import (  # noqa: E402
    DEFAULT_DATOS_DIR,
    DEFAULT_PERFIL_DIR,
    agregar_mensajes_jsonl,
    cargar_estado,
    cargar_ids_jsonl,
    clave_dd_mm,
    configurar_logger,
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
    sanitizar_nombre_archivo,
)

# Bandera global para corte limpio con Ctrl+C
_DETENER = False


def _manejar_sigint(signum: int, frame: Any) -> None:
    global _DETENER
    _DETENER = True


def _esperar_interrumpible(segundos: float) -> bool:
    """Duerme en tramos cortos para responder rápido a Ctrl+C. Devuelve False si se pidió detener."""
    fin = time.monotonic() + max(0.0, segundos)
    while time.monotonic() < fin:
        if _DETENER:
            return False
        time.sleep(min(0.25, max(0.0, fin - time.monotonic())))
    return not _DETENER


def _pausa_humana(min_s: float, max_s: float) -> bool:
    return _esperar_interrumpible(random.uniform(min_s, max_s))


# Script JS de SOLO LECTURA para inspeccionar filas visibles en #pane-side
_JS_LISTAR_CHATS = r"""
() => {
  const pane = document.querySelector('#pane-side');
  if (!pane) return [];
  const rows = pane.querySelectorAll('[role="listitem"], [role="row"]');
  const res = [];
  for (const row of rows) {
    const titleEl = row.querySelector('span[dir="auto"][title]') || row.querySelector('span[title]');
    const title = titleEl ? (titleEl.getAttribute('title') || titleEl.textContent || '').trim() : '';
    if (!title) continue;

    // Preview (último mensaje visible en la lista)
    const spansTitle = Array.from(row.querySelectorAll('span[title]'))
      .map(s => (s.getAttribute('title') || s.textContent || '').trim())
      .filter(Boolean);
    const preview = spansTitle.length > 1 ? spansTitle[spansTitle.length - 1] : '';

    // Hora / fecha en la lista
    let horaLista = '';
    const divs = Array.from(row.querySelectorAll('div, span'));
    for (const el of divs) {
      if (el.children.length === 0) {
        const txt = (el.textContent || '').trim();
        if (/^(\d{1,2}:\d{2}(\s*[ap]\.?\s*m\.?)?|ayer|hoy|yesterday|today|ontem|hoje|\d{1,2}\/\d{1,2}\/\d{2,4})$/i.test(txt)) {
          horaLista = txt;
          break;
        }
      }
    }

    // Indicador de no leídos (solo lectura)
    const unreadEl = row.querySelector('[aria-label*="no leído"], [aria-label*="no leídos"], [aria-label*="unread"], [data-testid="icon-unread-count"]');
    const noLeidos = unreadEl ? ((unreadEl.textContent || '').trim() || '1') : '';

    // Pista de si es grupo
    const esGrupoIcono = Boolean(row.querySelector('[data-icon="default-group"], [data-icon="default-group-refreshed"]'));
    const rect = row.getBoundingClientRect();
    res.push({
      title,
      preview,
      horaLista,
      noLeidos,
      esGrupoIcono,
      top: rect.top,
      height: rect.height
    });
  }
  return res;
}
"""


# Script JS de SOLO LECTURA para extraer mensajes del chat abierto (#main)
_JS_EXTRAER_MENSAJES = r"""
() => {
  const main = document.querySelector('#main');
  if (!main) return { header: '', esGrupo: false, mensajes: [] };

  const headerEl = main.querySelector('header span[dir="auto"][title]') || main.querySelector('header span[dir="auto"]');
  const header = headerEl ? (headerEl.getAttribute('title') || headerEl.textContent || '').trim() : '';

  // Pista de grupo en el encabezado (subtítulo con miembros o comas)
  const headerSub = Array.from(main.querySelectorAll('header span[title], header span[dir="auto"]'))
    .map(s => (s.textContent || '').trim())
    .join(' | ');
  const esGrupo = /NC\s*VARGAS/i.test(header) ||
    /haz clic aqu[ií] para obtener info\. del grupo|click here for group info|clique aqui para dados do grupo|t[uú],|you,/i.test(headerSub) ||
    (headerSub.includes(',') && headerSub.length > header.length + 5);

  function extraerTextoConEmojis(node) {
    if (!node) return '';
    let out = '';
    for (const child of node.childNodes) {
      if (child.nodeType === Node.TEXT_NODE) {
        out += child.nodeValue || '';
      } else if (child.nodeType === Node.ELEMENT_NODE) {
        const tag = child.tagName.toLowerCase();
        if (tag === 'img') {
          const alt = child.getAttribute('alt') || '';
          out += alt;
        } else if (tag === 'br') {
          out += '\n';
        } else {
          out += extraerTextoConEmojis(child);
        }
      }
    }
    return out;
  }

  const rows = main.querySelectorAll('[role="row"]');
  const items = [];
  let fechaDivisor = '';

  for (const row of rows) {
    const msgNode = row.querySelector('[data-id]');
    if (!msgNode) {
      // Posible divisor de fecha (HOY, AYER, 1/12/2026, lunes, etc.)
      const txt = (row.innerText || '').trim();
      if (txt && txt.length <= 40 && !/cifrados de extremo a extremo|end-to-end encrypted/i.test(txt)) {
        fechaDivisor = txt;
      }
      continue;
    }

    const dataId = msgNode.getAttribute('data-id') || '';
    if (!dataId) continue;

    const esSaliente = dataId.startsWith('true_') || Boolean(msgNode.querySelector('.message-out')) || msgNode.classList.contains('message-out');

    const preEl = msgNode.querySelector('[data-pre-plain-text]');
    const prePlain = preEl ? (preEl.getAttribute('data-pre-plain-text') || '') : '';

    // Autor visible en la cabecera de la burbuja (para mensajes multimedia sin prePlain)
    let autorDom = '';
    const authorCand = msgNode.querySelector('[data-testid="author"], span[dir="auto"]._ahxt, span[aria-label] > span[dir="auto"]');
    if (authorCand) {
      autorDom = extraerTextoConEmojis(authorCand).trim();
    } else {
      // Buscar el primer span de color de remitente dentro de la burbuja entrante
      const roleBtn = msgNode.querySelector('div[role="button"] span[dir="auto"]');
      if (roleBtn && !esSaliente) {
        const cand = extraerTextoConEmojis(roleBtn).trim();
        if (cand && cand.length <= 60 && !/^\d{1,2}:\d{2}/.test(cand)) {
          autorDom = cand;
        }
      }
    }

    // Texto principal / pie de foto (preservando emojis como ❌, ⚠️, 🚀)
    const textBlocks = Array.from(msgNode.querySelectorAll('.selectable-text.copyable-text'));
    let texto = '';
    if (textBlocks.length > 0) {
      texto = textBlocks.map(b => extraerTextoConEmojis(b)).join('\n').trim();
    }

    // Hora al pie de la burbuja
    let horaDom = '';
    const metaEl = msgNode.querySelector('[data-testid="msg-meta"]');
    if (metaEl) {
      const m = (metaEl.textContent || '').match(/\d{1,2}:\d{2}(?:\s*[ap]\.?\s*m\.?)?/i);
      if (m) horaDom = m[0];
    }
    if (!horaDom) {
      const spans = Array.from(msgNode.querySelectorAll('span')).reverse();
      for (const sp of spans) {
        if (sp.children.length === 0) {
          const t = (sp.textContent || '').trim();
          if (/^\d{1,2}:\d{2}(?:\s*[ap]\.?\s*m\.?)?$/i.test(t)) {
            horaDom = t;
            break;
          }
        }
      }
    }

    // Detectar tipo de mensaje y fuentes multimedia
    const rawText = (msgNode.innerText || '').trim();
    let tipo = 'texto';
    let imgSrc = '';
    let imgW = 0;
    let imgH = 0;
    let docNombre = '';
    let tieneDescargaDoc = false;

    if (/se elimin[oó] este mensaje|this message was deleted|esta mensagem foi apagada/i.test(rawText)) {
      tipo = 'eliminado';
      if (!texto) texto = 'Se eliminó este mensaje.';
    } else if (msgNode.querySelector('[data-testid="sticker"], img[src*="sticker"]')) {
      tipo = 'sticker';
    } else if (msgNode.querySelector('[data-icon="audio-play"], [data-testid="audio-play"], [data-icon="ptt-status"]')) {
      tipo = 'audio';
    } else {
      // Revisar documento (PDF / XLSX / etc.)
      const docTitleEl = msgNode.querySelector('[data-testid="document-thumb"] span[title], span[title$=".pdf" i], span[title$=".xlsx" i], span[title$=".xls" i], span[title$=".csv" i]');
      const docIcon = msgNode.querySelector('[data-icon*="document"], [data-icon="audio-download"], [data-icon="download"]');
      if (docTitleEl) {
        docNombre = (docTitleEl.getAttribute('title') || docTitleEl.textContent || '').trim();
      } else if (docIcon) {
        const mdoc = rawText.match(/([^\n]+\.(?:pdf|xlsx|xls|csv|docx?))\b/i);
        if (mdoc) docNombre = mdoc[1].trim();
      }

      if (docNombre || /\bPDF\b|\bXLSX\b|\bdocumento\b/i.test(rawText) && docIcon) {
        if (/\.xlsx?$/i.test(docNombre) || /\bXLSX?\b/i.test(rawText)) {
          tipo = 'excel_operadora';
        } else {
          tipo = /\.pdf$/i.test(docNombre) || /\bPDF\b/i.test(rawText) ? 'pdf' : 'documento';
        }
        tieneDescargaDoc = Boolean(docIcon);
      } else {
        // Revisar imagen real (excluyendo emojis y avatares pequeños)
        const imgs = Array.from(msgNode.querySelectorAll('img'));
        for (const im of imgs) {
          const src = im.getAttribute('src') || '';
          const cls = im.className || '';
          const alt = im.getAttribute('alt') || '';
          if (cls.includes('emoji') || (alt && alt.length <= 4 && !src.startsWith('blob:'))) continue;
          const w = im.naturalWidth || im.clientWidth || 0;
          const h = im.naturalHeight || im.clientHeight || 0;
          if ((src.startsWith('blob:') || src.startsWith('data:image')) && Math.max(w, h) >= 60) {
            tipo = 'imagen';
            imgSrc = src;
            imgW = w;
            imgH = h;
            break;
          }
        }
      }
    }

    items.push({
      dataId,
      esSaliente,
      prePlain,
      autorDom,
      fechaDivisor,
      horaDom,
      texto,
      tipo,
      imgSrc,
      imgW,
      imgH,
      docNombre,
      tieneDescargaDoc
    });
  }

  return { header, esGrupo, mensajes: items };
}
"""


_JS_FETCH_BLOB_B64 = r"""
async (url) => {
  try {
    const resp = await fetch(url);
    if (!resp.ok) return null;
    const blob = await resp.blob();
    const mime = blob.type || '';
    const buf = await blob.arrayBuffer();
    const bytes = new Uint8Array(buf);
    let bin = '';
    const chunk = 0x8000;
    for (let i = 0; i < bytes.length; i += chunk) {
      bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
    }
    return { mime, b64: btoa(bin), size: bytes.length };
  } catch (e) {
    return null;
  }
}
"""


def _ext_desde_mime_o_nombre(mime: str, nombre: str, tipo: str) -> str:
    if nombre and "." in nombre:
        ext = Path(nombre).suffix.lower().lstrip(".")
        if ext in ("jpg", "jpeg", "png", "webp", "pdf", "xlsx", "xls", "csv"):
            return "jpg" if ext == "jpeg" else ext
    if mime:
        m = mime.split(";")[0].strip().lower()
        mapa = {
            "image/jpeg": "jpg",
            "image/png": "png",
            "image/webp": "webp",
            "application/pdf": "pdf",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
        }
        if m in mapa:
            return mapa[m]
        guess = mimetypes.guess_extension(m)
        if guess:
            return guess.lstrip(".")
    return "pdf" if tipo == "pdf" else "jpg"


def detectar_estado_sesion(page: Any) -> str:
    """Devuelve: 'conectado' | 'qr' | 'cargando'."""
    try:
        if page.locator("#pane-side").is_visible(timeout=500):
            return "conectado"
    except Exception:
        pass

    try:
        qr_info = page.evaluate(
            r"""() => {
              const canvas = document.querySelector('canvas[aria-label], div[data-ref] canvas, canvas');
              const txt = (document.body ? document.body.innerText : '') || '';
              const hayTextoQr = /escanea el c[oó]digo|scan the code|link with phone number|vincular con el n[uú]mero|usa whatsapp en tu computadora|use whatsapp on your computer|inicia sesi[oó]n en whatsapp/i.test(txt);
              const hayCarga = /cargando tus chats|loading your chats|organizando mensajes|syncing/i.test(txt);
              const hayCanvasVisible = Boolean(canvas && canvas.getBoundingClientRect().width >= 100);
              return { hayCanvasVisible, hayTextoQr, hayCarga };
            }"""
        )
        if qr_info.get("hayCanvasVisible") or qr_info.get("hayTextoQr"):
            return "qr"
        if qr_info.get("hayCarga"):
            return "cargando"
    except Exception:
        pass
    return "cargando"


def esperar_vinculacion(page: Any, logger: Any, esperar_qr_seg: int | None) -> bool:
    """Espera a que WhatsApp Web esté vinculado. Si muestra QR, avisa y espera sin error.

    Devuelve True si quedó conectado; False si salió limpio por Ctrl+C o --esperar-qr.
    """
    inicio = time.monotonic()
    qr_anunciado = False
    ultimo_latido = 0.0

    while not _DETENER:
        estado = detectar_estado_sesion(page)
        if estado == "conectado":
            logger.info("WhatsApp Web vinculado y listo (#pane-side visible).")
            return True

        ahora = time.monotonic()
        if estado == "qr":
            if not qr_anunciado:
                logger.info(
                    "QR visible en la ventana de WhatsApp Web. "
                    "Escanea con el celular de la empresa (Dispositivos vinculados -> Vincular un dispositivo). "
                    "Esperando sin error (Ctrl+C para salir limpio)..."
                )
                qr_anunciado = True
                ultimo_latido = ahora
            elif ahora - ultimo_latido >= 30:
                logger.info("Sigo esperando el escaneo del QR en la ventana abierta...")
                ultimo_latido = ahora
        else:
            if ahora - ultimo_latido >= 15:
                logger.info("Cargando WhatsApp Web...")
                ultimo_latido = ahora

        if esperar_qr_seg is not None and (ahora - inicio) >= esperar_qr_seg:
            logger.info(
                "Tiempo --esperar-qr (%ds) cumplido en estado '%s'. Salida limpia sin error.",
                esperar_qr_seg,
                estado,
            )
            return False

        if not _esperar_interrumpible(1.5):
            return False

    return False


def obtener_chats_con_movimiento(
    page: Any,
    estado: dict[str, Any],
    filtro: str,
    grupos_explicitos: set[str] | None,
    solo_grupos: bool,
    forzar: bool,
    max_scroll_lista: int,
    logger: Any,
) -> list[dict[str, Any]]:
    """Recorre suavemente #pane-side (solo lectura) y devuelve los chats con actividad nueva."""
    vistos_titulo: dict[str, dict[str, Any]] = {}

    # Volver al inicio de #pane-side antes de barrer
    try:
        page.evaluate("() => { const p = document.querySelector('#pane-side'); if (p) p.scrollTop = 0; }")
    except Exception:
        pass
    if not _esperar_interrumpible(1.0):
        return []

    for paso in range(max_scroll_lista):
        if _DETENER:
            break
        filas = page.evaluate(_JS_LISTAR_CHATS) or []
        nuevos_en_paso = 0
        for fila in filas:
            tit = fila["title"]
            if tit not in vistos_titulo:
                vistos_titulo[tit] = fila
                nuevos_en_paso += 1

        # Avance suave hacia abajo en la lista lateral
        fin_scroll = page.evaluate(
            """() => {
              const p = document.querySelector('#pane-side');
              if (!p) return true;
              const antes = p.scrollTop;
              p.scrollTop = antes + Math.max(380, Math.floor(p.clientHeight * 0.75));
              return Math.abs(p.scrollTop - antes) < 5;
            }"""
        )
        if fin_scroll or (paso >= 2 and nuevos_en_paso == 0):
            break
        if not _pausa_humana(0.8, 1.5):
            break

    # Regresar suavemente arriba
    try:
        page.evaluate("() => { const p = document.querySelector('#pane-side'); if (p) p.scrollTop = 0; }")
    except Exception:
        pass

    grupos_estado = estado.get("grupos", {})
    seleccionados: list[dict[str, Any]] = []
    filtro_low = (filtro or "").strip().lower()

    for tit, fila in vistos_titulo.items():
        clave = normalizar_grupo(tit)
        if grupos_explicitos:
            if clave not in grupos_explicitos and tit.upper() not in grupos_explicitos:
                continue
        else:
            if filtro_low and filtro_low not in tit.lower():
                continue
            if solo_grupos and not (fila.get("esGrupoIcono") or "nc vargas" in tit.lower() or ":" in (fila.get("preview") or "")):
                continue

        prev = grupos_estado.get(clave, {})
        huella_actual = f"{fila.get('horaLista', '')}||{fila.get('preview', '')}"
        huella_previa = prev.get("ultima_huella_lista", "")
        hay_no_leidos = bool(fila.get("noLeidos"))

        if forzar or not prev or hay_no_leidos or (huella_actual != huella_previa):
            fila["clave_grupo"] = clave
            fila["huella_lista"] = huella_actual
            seleccionados.append(fila)

    logger.info(
        "Lista lateral escaneada: %d chats visibles, %d grupos con actividad nueva para revisar.",
        len(vistos_titulo),
        len(seleccionados),
    )
    return seleccionados


def abrir_chat_por_titulo(page: Any, titulo: str, max_scroll_lista: int) -> bool:
    """Busca el título en #pane-side desplazándose suavemente y hace clic SOLO en la fila del chat."""
    try:
        page.evaluate("() => { const p = document.querySelector('#pane-side'); if (p) p.scrollTop = 0; }")
    except Exception:
        return False

    for _ in range(max_scroll_lista):
        if _DETENER:
            return False
        loc = page.locator("#pane-side span[title]").filter(has_text=re.compile(f"^{re.escape(titulo)}$")).first
        try:
            if loc.count() > 0 and loc.is_visible(timeout=500):
                loc.click(timeout=5000)
                return True
        except Exception:
            pass
        # Coincidencia exacta por atributo title vía locator CSS/XPath seguro
        try:
            encontrado = page.evaluate(
                """(target) => {
                  const p = document.querySelector('#pane-side');
                  if (!p) return false;
                  const spans = p.querySelectorAll('span[title]');
                  for (const sp of spans) {
                    if ((sp.getAttribute('title') || '').trim() === target) {
                      sp.scrollIntoView({ block: 'center' });
                      return true;
                    }
                  }
                  return false;
                }""",
                titulo,
            )
            if encontrado:
                # Clic seguro en la fila que contiene ese span[title]
                box = page.evaluate(
                    """(target) => {
                      const p = document.querySelector('#pane-side');
                      if (!p) return null;
                      for (const sp of p.querySelectorAll('span[title]')) {
                        if ((sp.getAttribute('title') || '').trim() === target) {
                          const r = sp.getBoundingClientRect();
                          return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
                        }
                      }
                      return null;
                    }""",
                    titulo,
                )
                if box:
                    page.mouse.click(box["x"], box["y"])
                    return True
        except Exception:
            pass

        fin = page.evaluate(
            """() => {
              const p = document.querySelector('#pane-side');
              if (!p) return true;
              const antes = p.scrollTop;
              p.scrollTop = antes + Math.max(380, Math.floor(p.clientHeight * 0.75));
              return Math.abs(p.scrollTop - antes) < 5;
            }"""
        )
        if fin:
            break
        if not _pausa_humana(0.6, 1.1):
            return False
    return False


def descargar_media_mensaje(
    page: Any,
    msg: dict[str, Any],
    grupo_dir: Path,
    dd_mm: str,
    hora_hhmm: str,
    logger: Any,
) -> tuple[str | None, str | None, str | None]:
    """Descarga adjunto del mensaje:
    - Comprobantes (imagen / PDF / otro doc) -> wa_vivo\\<GRUPO>\\<dd-mm>\\media\\<hora>_<id>.<ext>
    - Cajas de operadoras (.xlsx / .xls)     -> wa_vivo\\<GRUPO>\\<dd-mm>\\operadora\\<nombre>.xlsx
      (APARTE de media\\, solo como referencia para comparar).

    Nunca escribe ni toca <footer>.
    Devuelve: (media_rel, operadora_rel, nombre_original).
    """
    tipo = msg.get("tipo")
    if tipo not in ("imagen", "pdf", "documento", "excel_operadora"):
        return None, None, None

    data_id = msg["dataId"]
    base_nombre = f"{hora_segura_archivo(hora_hhmm)}_{id_corto(data_id)}"
    doc_orig = msg.get("docNombre") or None
    media_dir = grupo_dir / dd_mm / "media"

    # 1) Imagen con blob: ya cargada -> leer bytes directamente sin clics
    img_src = msg.get("imgSrc") or ""
    if tipo == "imagen" and img_src.startswith("blob:") and max(msg.get("imgW", 0), msg.get("imgH", 0)) >= 200:
        datos = page.evaluate(_JS_FETCH_BLOB_B64, img_src)
        if datos and datos.get("b64") and datos.get("size", 0) >= 2048:
            ext = _ext_desde_mime_o_nombre(datos.get("mime", ""), "", "imagen")
            media_dir.mkdir(parents=True, exist_ok=True)
            destino = media_dir / f"{base_nombre}.{ext}"
            destino.write_bytes(base64.b64decode(datos["b64"]))
            return f"{dd_mm}/media/{destino.name}", None, doc_orig

    # 2) Documento / PDF / Excel de operadora -> botón de descarga dentro de la propia burbuja [data-id]
    if tipo in ("pdf", "documento", "excel_operadora"):
        try:
            burbuja = page.locator(f'#main [data-id="{data_id}"]').first
            btn_dl = burbuja.locator(
                '[data-icon="audio-download"], [data-icon="download"], '
                '[aria-label*="Descargar"], [aria-label*="Download"]'
            ).first
            if btn_dl.count() > 0:
                with page.expect_download(timeout=20000) as dl_info:
                    btn_dl.click(timeout=5000)
                dl = dl_info.value
                sugerido = dl.suggested_filename or doc_orig or ""
                ext = _ext_desde_mime_o_nombre("", sugerido, tipo)

                # Si es .xlsx / .xls de cierre de operadora -> guardar en operadora/, NUNCA en media/
                if tipo == "excel_operadora" or ext in ("xlsx", "xls") or es_excel_operadora(sugerido):
                    dt_xls = fecha_desde_excel_operadora(sugerido or doc_orig)
                    dd_mm_op = dt_xls.strftime("%d-%m") if dt_xls else dd_mm
                    op_dir = grupo_dir / dd_mm_op / "operadora"
                    op_dir.mkdir(parents=True, exist_ok=True)
                    nombre_op = sanitizar_nombre_archivo(sugerido or doc_orig or f"{base_nombre}.{ext}", f"{base_nombre}.{ext}")
                    if not Path(nombre_op).suffix:
                        nombre_op = f"{nombre_op}.{ext}"
                    destino = op_dir / nombre_op
                    if destino.exists():
                        destino = op_dir / f"{Path(nombre_op).stem}_{id_corto(data_id, 6)}{Path(nombre_op).suffix}"
                    dl.save_as(str(destino))
                    _pausa_humana(0.6, 1.2)
                    return None, f"{dd_mm_op}/operadora/{destino.name}", (sugerido or doc_orig)

                media_dir.mkdir(parents=True, exist_ok=True)
                destino = media_dir / f"{base_nombre}.{ext}"
                dl.save_as(str(destino))
                _pausa_humana(0.6, 1.2)
                return f"{dd_mm}/media/{destino.name}", None, (sugerido or doc_orig)
        except Exception as exc:
            logger.warning("No se pudo descargar documento %s: %s", data_id[-12:], exc)
        return None, None, doc_orig

    # 3) Imagen miniatura -> abrir visor de imagen de esa burbuja, descargar y cerrar con Escape
    if tipo == "imagen":
        try:
            burbuja = page.locator(f'#main [data-id="{data_id}"]').first
            img_el = burbuja.locator('img[src^="blob:"], img[src^="data:image"]').first
            if img_el.count() > 0:
                img_el.click(timeout=5000)
                _pausa_humana(1.0, 1.8)
                # Intentar descargar con el botón de descarga del visor
                dl_btn = page.locator(
                    '[data-testid="media-viewer"] [data-icon="download"], '
                    '[aria-label="Descargar"], [aria-label="Download"]'
                ).first
                if dl_btn.count() > 0 and dl_btn.is_visible(timeout=2000):
                    with page.expect_download(timeout=15000) as dl_info:
                        dl_btn.click(timeout=5000)
                    dl = dl_info.value
                    sugerido = dl.suggested_filename or ""
                    ext = _ext_desde_mime_o_nombre("", sugerido, "imagen")
                    media_dir.mkdir(parents=True, exist_ok=True)
                    destino = media_dir / f"{base_nombre}.{ext}"
                    dl.save_as(str(destino))
                    page.keyboard.press("Escape")
                    _pausa_humana(0.5, 1.0)
                    return f"{dd_mm}/media/{destino.name}", None, (sugerido or doc_orig)
                # Fallback: leer la imagen más grande del visor si es blob:
                visor_src = page.evaluate(
                    """() => {
                      const imgs = Array.from(document.querySelectorAll('img[src^="blob:"]'));
                      imgs.sort((a, b) => (b.naturalWidth * b.naturalHeight) - (a.naturalWidth * a.naturalHeight));
                      return imgs.length ? imgs[0].getAttribute('src') : null;
                    }"""
                )
                page.keyboard.press("Escape")
                _pausa_humana(0.4, 0.8)
                if visor_src:
                    datos = page.evaluate(_JS_FETCH_BLOB_B64, visor_src)
                    if datos and datos.get("b64") and datos.get("size", 0) >= 2048:
                        ext = _ext_desde_mime_o_nombre(datos.get("mime", ""), "", "imagen")
                        media_dir.mkdir(parents=True, exist_ok=True)
                        destino = media_dir / f"{base_nombre}.{ext}"
                        destino.write_bytes(base64.b64decode(datos["b64"]))
                        return f"{dd_mm}/media/{destino.name}", None, doc_orig
        except Exception as exc:
            logger.warning("No se pudo descargar imagen %s: %s", data_id[-12:], exc)
            try:
                page.keyboard.press("Escape")
            except Exception:
                pass

    return None, None, doc_orig


def leer_grupo_abierto(
    page: Any,
    clave_grupo: str,
    titulo_wa: str,
    huella_lista: str,
    datos_dir: Path,
    estado: dict[str, Any],
    nombre_propio: str,
    solo_grupos: bool,
    max_scroll_chat: int,
    logger: Any,
) -> int:
    """Lee mensajes nuevos del chat actualmente abierto en #main y los guarda incrementalmente."""
    grupo_dir = datos_dir / clave_grupo
    jsonl_path = grupo_dir / "mensajes.jsonl"
    ids_existentes = cargar_ids_jsonl(jsonl_path)
    prev_grupo = estado.get("grupos", {}).get(clave_grupo, {})
    ultimo_id_previo = prev_grupo.get("ultimo_id")
    for old_id in prev_grupo.get("ids_vistos", []):
        ids_existentes.add(str(old_id))

    # Subir suavemente si el último ID conocido no está todavía en el DOM (tope humano max_scroll_chat)
    for _ in range(max_scroll_chat):
        if _DETENER:
            break
        datos_dom = page.evaluate(_JS_EXTRAER_MENSAJES)
        msgs_dom = datos_dom.get("mensajes", [])
        if solo_grupos and not datos_dom.get("esGrupo") and "nc vargas" not in titulo_wa.lower():
            logger.info("Saltando '%s': no parece grupo de empresa.", titulo_wa)
            return 0
        ids_dom = {m["dataId"] for m in msgs_dom}
        if ultimo_id_previo and ultimo_id_previo in ids_dom:
            break
        # Si ya estamos viendo mensajes del día anterior (encerrando) en primera lectura, no subir más
        if not ultimo_id_previo and any("encerrando" in (m.get("texto") or "").lower() for m in msgs_dom):
            break
        subio = page.evaluate(
            """() => {
              const sc = document.querySelector('#main [role="application"]')?.parentElement
                      || document.querySelector('#main div[tabindex="-1"]');
              if (!sc || sc.scrollTop <= 5) return false;
              sc.scrollTop = Math.max(0, sc.scrollTop - Math.max(450, Math.floor(sc.clientHeight * 0.8)));
              return true;
            }"""
        )
        if not subio:
            break
        if not _pausa_humana(0.9, 1.6):
            break

    datos_dom = page.evaluate(_JS_EXTRAER_MENSAJES)
    msgs_dom = datos_dom.get("mensajes", [])
    if not msgs_dom:
        return 0

    hoy = datetime.date.today()
    fecha_actual = hoy.strftime("%d/%m/%Y")
    ultimo_autor_entrante = ""
    nuevos_registros: list[dict[str, Any]] = []
    ultimo_id_visto = ultimo_id_previo

    for raw in msgs_dom:
        if _DETENER:
            break
        data_id = raw["dataId"]
        ultimo_id_visto = data_id

        # Resolver fecha / hora / autor manteniendo continuidad en burbujas agrupadas
        f_div = parsear_fecha_flexible(raw.get("fechaDivisor", ""), referencia=hoy)
        if f_div:
            fecha_actual = f_div.strftime("%d/%m/%Y")

        f_pre, h_pre, a_pre = parsear_pre_plain_text(raw.get("prePlain", ""), referencia=hoy)
        fecha_msg = f_pre or fecha_actual
        hora_msg = h_pre or normalizar_hora_24(raw.get("horaDom", ""))

        if a_pre:
            autor_msg = a_pre
            if not raw.get("esSaliente"):
                ultimo_autor_entrante = autor_msg
        elif raw.get("autorDom"):
            autor_msg = raw["autorDom"]
            if not raw.get("esSaliente"):
                ultimo_autor_entrante = autor_msg
        elif raw.get("esSaliente"):
            autor_msg = nombre_propio
        else:
            autor_msg = ultimo_autor_entrante or titulo_wa

        if data_id in ids_existentes:
            continue

        dd_mm = clave_dd_mm(fecha_msg)
        media_rel, operadora_rel, media_orig = descargar_media_mensaje(
            page, raw, grupo_dir, dd_mm, hora_msg, logger
        )

        tipo_final = raw.get("tipo") or "texto"
        if operadora_rel or es_excel_operadora(media_orig):
            tipo_final = "excel_operadora"

        texto_msg = raw.get("texto") or ""
        es_saldo_op = es_mensaje_saldo_operadora(autor_msg, texto_msg)
        if es_saldo_op:
            # Guardar copia de referencia del mensaje de saldo en <dd-mm>/operadora/
            saldos_path = grupo_dir / dd_mm / "operadora" / "saldos_operadora.jsonl"
            agregar_mensajes_jsonl(
                saldos_path,
                [
                    {
                        "id": data_id,
                        "fecha": fecha_msg,
                        "hora": hora_msg,
                        "autor": autor_msg,
                        "texto": texto_msg,
                        "ts_captura": datetime.datetime.now().isoformat(timespec="seconds"),
                    }
                ],
            )

        reg = {
            "id": data_id,
            "fecha": fecha_msg,
            "hora": hora_msg,
            "autor": autor_msg,
            "texto": texto_msg,
            "tipo": tipo_final,
            "media": media_rel,
            "operadora_archivo": operadora_rel,
            "media_orig": media_orig,
            "es_saldo_operadora": es_saldo_op,
            "ts_captura": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        nuevos_registros.append(reg)
        ids_existentes.add(data_id)

    agregados = agregar_mensajes_jsonl(jsonl_path, nuevos_registros)

    # Actualizar estado.json inmediatamente tras cada grupo
    ids_recientes = list(ids_existentes)[-400:]
    estado.setdefault("grupos", {})[clave_grupo] = {
        "titulo_wa": titulo_wa,
        "ultimo_id": ultimo_id_visto,
        "ultima_huella_lista": huella_lista,
        "ultima_lectura": datetime.datetime.now().isoformat(timespec="seconds"),
        "total_guardados": len(ids_existentes),
        "ids_vistos": ids_recientes,
    }
    guardar_estado(datos_dir, estado)
    logger.info(
        "[%s] %d mensajes nuevos guardados (total acumulado: %d).",
        clave_grupo,
        agregados,
        len(ids_existentes),
    )
    return agregados


def ejecutar_vuelta(page: Any, args: argparse.Namespace, datos_dir: Path, logger: Any) -> tuple[int, int]:
    """Ejecuta una pasada incremental sobre los grupos con mensajes nuevos."""
    estado = cargar_estado(datos_dir)
    grupos_exp = (
        {normalizar_grupo(g) for g in args.grupos.split(",") if g.strip()}
        if args.grupos
        else None
    )
    candidatos = obtener_chats_con_movimiento(
        page=page,
        estado=estado,
        filtro=args.filtro,
        grupos_explicitos=grupos_exp,
        solo_grupos=not args.incluir_privados,
        forzar=args.forzar,
        max_scroll_lista=args.max_scroll_lista,
        logger=logger,
    )

    grupos_leidos = 0
    total_nuevos = 0
    for fila in candidatos[: args.max_grupos]:
        if _DETENER:
            break
        tit = fila["title"]
        clave = fila["clave_grupo"]
        logger.info("Abriendo grupo '%s' (%s) en modo solo lectura...", tit, clave)
        if not abrir_chat_por_titulo(page, tit, args.max_scroll_lista):
            logger.warning("No se pudo abrir '%s' en la lista lateral.", tit)
            continue
        if not _pausa_humana(1.5, 2.5):
            break
        n = leer_grupo_abierto(
            page=page,
            clave_grupo=clave,
            titulo_wa=tit,
            huella_lista=fila["huella_lista"],
            datos_dir=datos_dir,
            estado=estado,
            nombre_propio=args.nombre_propio,
            solo_grupos=not args.incluir_privados,
            max_scroll_chat=args.max_scroll_chat,
            logger=logger,
        )
        grupos_leidos += 1
        total_nuevos += n
        if not _pausa_humana(args.pausa_min, args.pausa_max):
            break

    logger.info("Vuelta terminada: %d grupos revisados, %d mensajes nuevos.", grupos_leidos, total_nuevos)
    return grupos_leidos, total_nuevos


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Lector incremental de WhatsApp Web OFICIAL (SOLO LEER) para NC Vargas."
    )
    modo = p.add_mutually_exclusive_group()
    modo.add_argument(
        "--una-vuelta",
        action="store_true",
        help="Recorre los grupos con mensajes nuevos una vez y termina.",
    )
    modo.add_argument(
        "--vigilar",
        type=float,
        metavar="MINUTOS",
        help="Repite la lectura cada N minutos hasta Ctrl+C.",
    )
    p.add_argument(
        "--datos",
        default=str(DEFAULT_DATOS_DIR),
        help=f"Carpeta de salida de mensajes y media (default: {DEFAULT_DATOS_DIR}).",
    )
    p.add_argument(
        "--perfil",
        default=str(DEFAULT_PERFIL_DIR),
        help=f"Carpeta del perfil persistente propio de Playwright (default: {DEFAULT_PERFIL_DIR}).",
    )
    p.add_argument(
        "--filtro",
        default="NC VARGAS",
        help='Subcadena para filtrar grupos (default: "NC VARGAS"; usa "" para todos los grupos).',
    )
    p.add_argument(
        "--grupos",
        default="",
        help='Lista opcional separada por comas de grupos específicos (ej: "LIDIANE,KARINA").',
    )
    p.add_argument(
        "--incluir-privados",
        action="store_true",
        help="Incluir chats 1 a 1 además de grupos (por defecto solo grupos).",
    )
    p.add_argument(
        "--forzar",
        action="store_true",
        help="Revisar todos los grupos filtrados aunque su vista previa lateral no haya cambiado.",
    )
    p.add_argument(
        "--esperar-qr",
        type=int,
        default=None,
        metavar="SEGUNDOS",
        help="Tiempo máximo de espera si el QR no ha sido escaneado (sin esto espera hasta Ctrl+C).",
    )
    p.add_argument(
        "--pausa-min",
        type=float,
        default=2.5,
        help="Pausa mínima en segundos entre grupos (ritmo humano, default: 2.5).",
    )
    p.add_argument(
        "--pausa-max",
        type=float,
        default=5.0,
        help="Pausa máxima en segundos entre grupos (ritmo humano, default: 5.0).",
    )
    p.add_argument(
        "--max-grupos",
        type=int,
        default=80,
        help="Máximo de grupos a abrir por vuelta (default: 80).",
    )
    p.add_argument(
        "--max-scroll-lista",
        type=int,
        default=12,
        help="Pasos máximos de scroll en la lista lateral (default: 12).",
    )
    p.add_argument(
        "--max-scroll-chat",
        type=int,
        default=6,
        help="Pasos máximos de scroll hacia arriba dentro de un chat (default: 6).",
    )
    p.add_argument(
        "--nombre-propio",
        default="PAGAMENTOS 🚀",
        help='Nombre a registrar para mensajes propios salientes sin autor en DOM (default: "PAGAMENTOS 🚀").',
    )
    return p


def main(argv: list[str] | None = None) -> int:
    signal.signal(signal.SIGINT, _manejar_sigint)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _manejar_sigint)

    parser = construir_parser()
    args = parser.parse_args(argv)
    if not args.una_vuelta and args.vigilar is None:
        args.una_vuelta = True

    datos_dir = Path(args.datos)
    perfil_dir = Path(args.perfil)
    datos_dir.mkdir(parents=True, exist_ok=True)
    perfil_dir.mkdir(parents=True, exist_ok=True)
    logger = configurar_logger(datos_dir, nombre="lector_wa")

    logger.info(
        "Iniciando lector_wa.py (SOLO LEER) | modo=%s | datos=%s | perfil=%s",
        f"vigilar {args.vigilar}m" if args.vigilar is not None else "una-vuelta",
        datos_dir,
        perfil_dir,
    )

    from playwright.sync_api import sync_playwright

    context = None
    try:
        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(perfil_dir),
                headless=False,
                accept_downloads=True,
                viewport={"width": 1280, "height": 860},
                args=["--disable-blink-features=AutomationControlled"],
            )
            page = context.pages[0] if context.pages else context.new_page()
            logger.info("Abriendo WhatsApp Web oficial (https://web.whatsapp.com) en ventana propia...")
            page.goto("https://web.whatsapp.com", wait_until="domcontentloaded", timeout=60000)

            vinculado = esperar_vinculacion(page, logger, args.esperar_qr)
            if not vinculado:
                logger.info("Finalizando limpio sin vinculación activa.")
                return 0

            if args.una_vuelta:
                ejecutar_vuelta(page, args, datos_dir, logger)
            else:
                intervalo_s = max(10.0, float(args.vigilar) * 60.0)
                ciclo = 0
                while not _DETENER:
                    ciclo += 1
                    logger.info("=== Ciclo de vigilancia #%d ===", ciclo)
                    ejecutar_vuelta(page, args, datos_dir, logger)
                    if _DETENER:
                        break
                    logger.info("Esperando %.1f min para el próximo ciclo (Ctrl+C para salir limpio)...", args.vigilar)
                    _esperar_interrumpible(intervalo_s)
    except KeyboardInterrupt:
        logger.info("Ctrl+C recibido: cierre limpio.")
    except Exception as exc:
        logger.exception("Error inesperado en lector_wa.py: %s", exc)
        return 1
    finally:
        if context is not None:
            try:
                context.close()
            except Exception:
                pass
        logger.info("Ventana de Playwright cerrada limpiamente.")

    return 0


if __name__ == "__main__":
    sys.exit(main())

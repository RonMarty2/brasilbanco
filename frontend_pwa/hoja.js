"use strict";
/* Pantalla Hoja por cliente (en español) — NC Vargas
 * Solo arma, propone y muestra; no envía mensajes ni toca bancos.
 */

const API_BASE = (window.location.protocol === "file:" || !window.location.origin || window.location.origin === "null")
  ? "http://localhost:8000"
  : window.location.origin;

const CLIENTES_DESTACADOS = ["YANAILDE", "MARCOS MEZA", "STALIN", "FABRICIO", "LUIZ HENRIQUE", "MARCIEL"];

const EstadoHoja = {
  clientes: [],
  diasDisponibles: [],
  ultimoResultado: null
};

function escaparHtml(texto) {
  if (texto === null || texto === undefined) return "";
  return String(texto)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatoNumero(valor, decimales = 2) {
  const num = Number(valor || 0);
  if (Number.isNaN(num)) return "0,00";
  return num.toLocaleString("es-BO", {
    minimumFractionDigits: decimales,
    maximumFractionDigits: decimales
  });
}

function formatoPrecio(valor) {
  if (valor === null || valor === undefined) return "Sin precio";
  const num = Number(valor);
  if (Number.isNaN(num)) return "Sin precio";
  return num.toFixed(3).replace(/0+$/, "").replace(/\.$/, "").replace(".", ",");
}

function dmyAIso(fechaDot) {
  const partes = String(fechaDot || "").split(".");
  if (partes.length !== 3) return "";
  return `${partes[2]}-${partes[1].padStart(2, "0")}-${partes[0].padStart(2, "0")}`;
}

function hoyBoliviaIso() {
  const ahora = new Date();
  const bolivia = new Date(ahora.getTime() - 4 * 60 * 60 * 1000);
  const yyyy = bolivia.getUTCFullYear();
  const mm = String(bolivia.getUTCMonth() + 1).padStart(2, "0");
  const dd = String(bolivia.getUTCDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

function limpiarMensajeError(mensaje, respaldo) {
  const txt = String(mensaje || "").trim();
  if (!txt || /[\\/]/.test(txt) || /\.py\b/i.test(txt)) {
    return respaldo;
  }
  return txt;
}

function mostrarError(mensaje) {
  const caja = document.getElementById("caja-error");
  if (!caja) return;
  if (!mensaje) {
    caja.textContent = "";
    caja.classList.add("hidden");
    return;
  }
  caja.textContent = mensaje;
  caja.classList.remove("hidden");
}

function actualizarPistaChat() {
  const sel = document.getElementById("select-cliente");
  const hint = document.getElementById("hint-chat-cliente");
  if (!sel || !hint) return;
  const info = EstadoHoja.clientes.find((c) => c.nombre === sel.value);
  if (!info) {
    hint.textContent = "";
    return;
  }
  if (info.tiene_chat) {
    hint.textContent = "Tiene chat guardado: también leerá los pagos en bolivianos del día.";
    hint.className = "text-[11px] text-emerald-400 mt-1";
  } else {
    hint.textContent = "No encontré el chat de este cliente: armará los reales y precios; los pagos en bolivianos quedarán para anotar a mano.";
    hint.className = "text-[11px] text-amber-300 mt-1";
  }
}

function renderClientes() {
  const sel = document.getElementById("select-cliente");
  const rapidos = document.getElementById("clientes-rapidos");
  if (!sel) return;

  sel.innerHTML = "";
  EstadoHoja.clientes.forEach((cli) => {
    const opt = document.createElement("option");
    opt.value = cli.nombre;
    opt.textContent = cli.tiene_chat ? `${cli.nombre} (con chat)` : cli.nombre;
    sel.appendChild(opt);
  });

  if (EstadoHoja.clientes.some((c) => c.nombre === "YANAILDE")) {
    sel.value = "YANAILDE";
  }
  actualizarPistaChat();

  if (rapidos) {
    rapidos.innerHTML = "";
    const nombresDisponibles = new Set(EstadoHoja.clientes.map((c) => c.nombre));
    CLIENTES_DESTACADOS.filter((n) => nombresDisponibles.has(n)).forEach((nombre) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = nombre;
      btn.className = "px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-slate-950 hover:bg-slate-800 text-slate-300 border border-slate-700 hover:border-emerald-500/60 transition";
      btn.addEventListener("click", () => {
        sel.value = nombre;
        actualizarPistaChat();
      });
      rapidos.appendChild(btn);
    });
  }
}

function renderDiasRapidos() {
  const cont = document.getElementById("dias-rapidos");
  const inputFecha = document.getElementById("input-fecha");
  if (!cont || !inputFecha) return;

  cont.innerHTML = "";
  const muestra = EstadoHoja.diasDisponibles.slice(0, 8);
  muestra.forEach((dmy) => {
    const iso = dmyAIso(dmy);
    if (!iso) return;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = dmy.replace(/\./g, "/");
    btn.className = "whitespace-nowrap px-2 py-0.5 rounded-md text-[11px] bg-slate-950 hover:bg-slate-800 text-slate-300 border border-slate-800 hover:border-emerald-500/50 transition";
    btn.addEventListener("click", () => {
      inputFecha.value = iso;
    });
    cont.appendChild(btn);
  });

  if (!inputFecha.value) {
    if (muestra.length > 0) {
      inputFecha.value = dmyAIso(muestra[0]);
    } else {
      inputFecha.value = hoyBoliviaIso();
    }
  }
}

async function cargarClientesYDias() {
  try {
    const res = await fetch(`${API_BASE}/api/hoja/clientes`);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(limpiarMensajeError(data.detail, "No se pudo cargar la lista de clientes."));
    }
    EstadoHoja.clientes = Array.isArray(data.clientes) ? data.clientes : [];
    EstadoHoja.diasDisponibles = Array.isArray(data.dias_disponibles) ? data.dias_disponibles : [];
    renderClientes();
    renderDiasRapidos();
  } catch (err) {
    mostrarError("No se pudo cargar la lista de clientes. Verifica que el programa esté abierto.");
    const sel = document.getElementById("select-cliente");
    if (sel) {
      sel.innerHTML = `<option value="YANAILDE">YANAILDE</option>`;
    }
    const inputFecha = document.getElementById("input-fecha");
    if (inputFecha && !inputFecha.value) {
      inputFecha.value = hoyBoliviaIso();
    }
  }
}

function renderComparacionReal(comp) {
  const caja = document.getElementById("caja-comparacion");
  if (!caja) return;
  if (!comp) {
    caja.innerHTML = "";
    caja.classList.add("hidden");
    return;
  }

  const tasasOk = comp.taxas_aciertos === comp.taxas_comparados;
  const pagosOk = comp.pagos_p_real_total === 0
    || (comp.pagos_p_hallados === comp.pagos_p_real_total && Math.abs((comp.n11_armada || 0) - (comp.n11_real || 0)) <= 0.02);
  const esIgual = comp.resultado === "IGUAL" && Math.abs(comp.a30_diferencia || 0) <= 0.02 && tasasOk && pagosOk;
  caja.className = esIgual
    ? "rounded-2xl p-4 sm:p-5 border bg-emerald-950/40 border-emerald-500/40 space-y-1.5"
    : "rounded-2xl p-4 sm:p-5 border bg-amber-950/45 border-amber-500/50 space-y-1.5";
  const titulo = esIgual
    ? `Coincide con tu hoja (${escaparHtml(comp.archivo_real || "hoja subida")})`
    : `Hay diferencias frente a tu hoja (${escaparHtml(comp.archivo_real || "hoja subida")})`;
  const faltaTxt = (comp.falta_en_armada || []).length ? comp.falta_en_armada.join(", ") : "ninguno";
  const sobraTxt = (comp.sobra_en_armada || []).length ? comp.sobra_en_armada.join(", ") : "ninguno";
  caja.innerHTML = `
    <h3 class="text-sm font-bold ${esIgual ? "text-emerald-300" : "text-amber-300"}">${titulo}</h3>
    <p class="text-xs text-slate-300">
      Reales: ${comp.reales_armada_cantidad} armado(s) frente a ${comp.reales_real_cantidad} en tu hoja ·
      Faltó: ${escaparHtml(faltaTxt)} · Sobró: ${escaparHtml(sobraTxt)} ·
      Precios exactos: ${comp.taxas_aciertos} de ${comp.taxas_comparados} ·
      Pagos Bs: ${comp.pagos_p_hallados} de ${comp.pagos_p_real_total} (enviado Bs ${formatoNumero(comp.n11_armada)} frente a Bs ${formatoNumero(comp.n11_real)}).
    </p>
  `;
  caja.classList.remove("hidden");
}

function renderPorConfirmar(lista) {
  const caja = document.getElementById("caja-por-confirmar");
  if (!caja) return;

  if (!lista || lista.length === 0) {
    caja.className = "rounded-2xl p-4 sm:p-5 border bg-emerald-950/40 border-emerald-500/40 space-y-1";
    caja.innerHTML = `
      <h3 class="text-sm font-bold text-emerald-300">Sin puntos por confirmar</h3>
      <p class="text-xs text-emerald-200/80">Todos los depósitos, precios y pagos leídos del día quedaron claros. Revisa los totales y descarga tu Excel.</p>
    `;
    return;
  }

  caja.className = "rounded-2xl p-4 sm:p-5 border bg-amber-950/45 border-amber-500/50 space-y-3";
  const itemsHtml = lista.map((item) => {
    const horaChip = item.hora
      ? `<span class="px-2 py-0.5 rounded-md bg-amber-500/20 text-amber-200 text-[11px] font-mono">${escaparHtml(item.hora)}</span>`
      : "";
    return `
      <div class="bg-slate-950/80 border border-amber-500/30 rounded-xl p-3 space-y-1">
        <div class="flex flex-wrap items-center gap-2">
          <span class="text-xs font-bold text-amber-300">${escaparHtml(item.titulo || "Punto por revisar")}</span>
          ${horaChip}
        </div>
        <p class="text-xs text-slate-300 leading-relaxed">${escaparHtml(item.detalle || "")}</p>
      </div>
    `;
  }).join("");

  caja.innerHTML = `
    <div class="flex flex-wrap items-center justify-between gap-2">
      <h3 class="text-sm font-extrabold text-amber-300">POR CONFIRMAR (${lista.length})</h3>
      <span class="text-[11px] text-amber-200/80">Revisa estos puntos antes de dar por cerrada la hoja</span>
    </div>
    <div class="space-y-2">${itemsHtml}</div>
  `;
}

function renderBloquesPrecio(data) {
  const cont = document.getElementById("lista-bloques");
  const sub = document.getElementById("sub-fuente-precios");
  if (!cont) return;

  if (sub) {
    sub.textContent = data.fuente_precios
      ? "Precios tomados de los avisos oficiales publicados por PAGAMENTOS."
      : "No se encontró el aviso de precio para este día.";
  }

  const bloques = data.bloques_precio || [];
  if (bloques.length === 0) {
    cont.innerHTML = `
      <div class="bg-slate-950 border border-slate-800 rounded-xl p-4 text-xs text-slate-400 text-center">
        No se encontraron depósitos en reales para este cliente en el día elegido.
      </div>
    `;
    return;
  }

  cont.innerHTML = bloques.map((blk) => {
    const tituloPrecio = blk.precio !== null && blk.precio !== undefined
      ? `Precio ${formatoPrecio(blk.precio)} Bs`
      : "Sin precio asignado";

    const filasHtml = (blk.pix || []).map((px, idx) => {
      const esDuda = px.estado === "POR_CONFIRMAR_DIA_ANT" || px.estado === "SIN_EVENTOS";
      const badgeClass = esDuda
        ? "bg-amber-500/20 text-amber-300 border-amber-500/40"
        : "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
      return `
        <tr class="border-t border-slate-800/80 text-xs">
          <td class="py-2 pr-2 text-slate-400 font-mono">${idx + 1}</td>
          <td class="py-2 pr-3 font-bold text-white font-mono">R$ ${formatoNumero(px.monto)}</td>
          <td class="py-2 pr-3 text-slate-300">${escaparHtml(px.pestana || "")}</td>
          <td class="py-2 pr-3 text-slate-300 font-mono">${escaparHtml(px.hora || "—")}</td>
          <td class="py-2 pr-3 text-slate-400">${escaparHtml(px.etiqueta || "")}</td>
          <td class="py-2">
            <span class="inline-block px-2 py-0.5 rounded-md border text-[11px] ${badgeClass}">
              ${escaparHtml(px.estado_texto || px.estado || "")}
            </span>
          </td>
        </tr>
      `;
    }).join("");

    return `
      <div class="bg-slate-950 border border-slate-800 rounded-xl overflow-hidden">
        <div class="bg-slate-900/90 px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-800">
          <div class="flex items-center gap-2">
            <span class="px-2 py-0.5 rounded-md bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 text-xs font-bold">
              Columna ${escaparHtml(blk.columna)}
            </span>
            <span class="text-sm font-bold text-white">${escaparHtml(tituloPrecio)}</span>
            <span class="text-xs text-slate-400">(${blk.cantidad_pix} depósito${blk.cantidad_pix === 1 ? "" : "s"})</span>
          </div>
          <div class="flex items-center gap-4 text-xs font-mono">
            <span class="text-slate-300">R$ <strong>${formatoNumero(blk.total_reales)}</strong></span>
            <span class="text-sky-300">Bs <strong>${formatoNumero(blk.total_bs)}</strong></span>
          </div>
        </div>
        <div class="overflow-x-auto px-4 py-1">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="text-[11px] text-slate-400 uppercase">
                <th class="py-2 pr-2">#</th>
                <th class="py-2 pr-3">Monto</th>
                <th class="py-2 pr-3">Cuenta</th>
                <th class="py-2 pr-3">Hora</th>
                <th class="py-2 pr-3">Etiqueta</th>
                <th class="py-2">Estado</th>
              </tr>
            </thead>
            <tbody>${filasHtml}</tbody>
          </table>
        </div>
      </div>
    `;
  }).join("");
}

function renderPagosBs(data) {
  const cont = document.getElementById("lista-pagos-bs");
  const sub = document.getElementById("sub-pagos-chat");
  if (!cont) return;

  const pagos = data.pagos_bs || {};
  const pagosDia = pagos.pagos_dia || [];

  if (sub) {
    if (data.chat_usado) {
      sub.textContent = `${pagos.fotos_pagamentos || 0} foto(s) de pago enviadas por PAGAMENTOS (~${pagos.pagos_estimados_por_foto || 0} pago(s)).`;
    } else {
      sub.textContent = "No hubo mensajes del chat disponibles para este día.";
    }
  }

  const partes = [];

  if (pagos.saldo_ayer !== null && pagos.saldo_ayer !== undefined) {
    const fechaAnt = pagos.saldo_ayer_fecha ? ` (${String(pagos.saldo_ayer_fecha).replace(/\./g, "/")})` : "";
    let sentido = "Sin saldo pendiente (0,00)";
    if (pagos.saldo_ayer < 0) sentido = "Debíamos al cliente";
    else if (pagos.saldo_ayer > 0) sentido = "El cliente nos debía";
    const estadoArr = pagos.arrastre_incluido
      ? `${sentido}${fechaAnt} · incluido al inicio de la columna P`
      : `${sentido}${fechaAnt} · solo informativo`;
    partes.push(`
      <div class="bg-slate-950 border border-sky-500/30 rounded-xl px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div>
          <span class="font-bold text-sky-300">Saldo de días anteriores</span>
          <p class="text-[11px] text-slate-400">${escaparHtml(estadoArr)}</p>
        </div>
        <span class="font-mono font-bold text-sky-300">Bs ${formatoNumero(pagos.saldo_ayer)}</span>
      </div>
    `);
  }

  if (pagosDia.length > 0) {
    const filas = pagosDia.map((monto, idx) => `
      <div class="bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 flex items-center justify-between text-xs">
        <span class="text-slate-300">Pago #${idx + 1} del día</span>
        <span class="font-mono font-bold text-emerald-400">Bs ${formatoNumero(monto)}</span>
      </div>
    `).join("");
    partes.push(filas);
  } else {
    partes.push(`
      <div class="bg-slate-950 border border-slate-800 rounded-xl p-3.5 text-xs text-slate-400">
        No se hallaron montos de pago escritos en el texto del chat para este día.
      </div>
    `);
  }

  cont.innerHTML = partes.join("");
}

function renderResultado(data) {
  EstadoHoja.ultimoResultado = data;
  const panel = document.getElementById("panel-resultado");
  if (panel) panel.classList.remove("hidden");

  const tot = data.totales || {};
  const pagos = data.pagos_bs || {};
  const excel = data.excel || {};

  document.getElementById("res-titulo").textContent = `${data.cliente} — ${String(data.fecha || "").replace(/\./g, "/")}`;
  const origenTexto = data.fuente_bass === "historico" ? "listas históricas" : "planillas de noviembre";
  document.getElementById("res-subtitulo").textContent =
    `Armada desde ${origenTexto}. ${data.pix_repetidos_descartados || 0} depósito(s) repetidos entre días descartados automáticamente.`;

  const badge = document.getElementById("res-badge-estado");
  const nDudas = (data.por_confirmar || []).length;
  if (nDudas === 0) {
    badge.textContent = "Lista para revisar y descargar";
    badge.className = "px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40";
  } else {
    badge.textContent = `${nDudas} punto(s) por confirmar`;
    badge.className = "px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40";
  }

  const btnDescarga = document.getElementById("btn-descargar-excel");
  btnDescarga.href = `${API_BASE}${excel.url_descarga || ""}`;
  btnDescarga.setAttribute("download", excel.archivo || "hoja.xlsx");
  document.getElementById("res-archivo-excel").textContent = `Archivo listo: ${excel.archivo || ""}`;

  document.getElementById("kpi-reales").textContent = `R$ ${formatoNumero(tot.total_reales)}`;
  document.getElementById("kpi-reales-sub").textContent = `${tot.cantidad_pix || 0} depósito(s)`;

  document.getElementById("kpi-debe").textContent = `Bs ${formatoNumero(tot.debe_bs)}`;

  document.getElementById("kpi-enviado").textContent = `Bs ${formatoNumero(tot.enviado_bs)}`;
  document.getElementById("kpi-enviado-sub").textContent = pagos.arrastre_incluido
    ? "Incluye saldo de días anteriores"
    : `${(pagos.pagos_dia || []).length} pago(s) leídos del chat`;

  const saldoEl = document.getElementById("kpi-saldo");
  saldoEl.textContent = `Bs ${formatoNumero(Math.abs(tot.diferencia_bs || 0))}`;
  document.getElementById("kpi-saldo-sub").textContent = tot.estado_saldo || "";
  if (tot.estado_saldo === "Pendiente de confirmar") {
    saldoEl.className = "text-lg font-extrabold text-amber-400 mt-1 font-mono";
  } else if (Math.abs(tot.diferencia_bs || 0) < 1) {
    saldoEl.className = "text-lg font-extrabold text-emerald-400 mt-1 font-mono";
  } else if ((tot.diferencia_bs || 0) < 0) {
    saldoEl.className = "text-lg font-extrabold text-amber-400 mt-1 font-mono";
  } else {
    saldoEl.className = "text-lg font-extrabold text-sky-400 mt-1 font-mono";
  }

  renderComparacionReal(data.comparacion_real);
  renderPorConfirmar(data.por_confirmar || []);
  renderBloquesPrecio(data);
  renderPagosBs(data);

  const cajaAvisos = document.getElementById("caja-avisos");
  const listaAvisos = document.getElementById("lista-avisos");
  const avisos = data.avisos || [];
  if (avisos.length > 0) {
    listaAvisos.innerHTML = avisos.map((a) => `<li>${escaparHtml(a)}</li>`).join("");
    cajaAvisos.classList.remove("hidden");
  } else {
    listaAvisos.innerHTML = "";
    cajaAvisos.classList.add("hidden");
  }
}

async function armarHojaActual() {
  const cliente = document.getElementById("select-cliente").value.trim();
  const dia = document.getElementById("input-fecha").value.trim();
  const inputReal = document.getElementById("input-hoja-real");
  const archivoReal = inputReal && inputReal.files && inputReal.files[0] ? inputReal.files[0] : null;

  if (!cliente || !dia) {
    mostrarError("Elige primero el cliente y el día.");
    return;
  }

  mostrarError("");
  const btn = document.getElementById("btn-armar");
  const estado = document.getElementById("estado-carga");
  btn.disabled = true;
  btn.classList.add("opacity-60", "cursor-not-allowed");
  estado.classList.remove("hidden");

  try {
    let res;
    if (archivoReal) {
      const formData = new FormData();
      formData.append("cliente", cliente);
      formData.append("dia", dia);
      formData.append("hoja_real", archivoReal);
      res = await fetch(`${API_BASE}/api/hoja/armar`, {
        method: "POST",
        body: formData
      });
    } else {
      res = await fetch(`${API_BASE}/api/hoja/armar`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cliente, dia })
      });
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(limpiarMensajeError(data.detail, "No se pudo armar la hoja de ese día."));
    }
    renderResultado(data);
  } catch (err) {
    mostrarError(limpiarMensajeError(err.message, "Ocurrió un problema al armar la hoja."));
  } finally {
    btn.disabled = false;
    btn.classList.remove("opacity-60", "cursor-not-allowed");
    estado.classList.add("hidden");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("form-hoja");
  const sel = document.getElementById("select-cliente");

  if (sel) {
    sel.addEventListener("change", actualizarPistaChat);
  }
  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      armarHojaActual();
    });
  }

  cargarClientesYDias();
});

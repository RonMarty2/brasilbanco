"use strict";
// Lógica del menú de 5 puestos (inicio.html) y la pantalla Cierre de la noche (cierre.html)

const API_BASE =
  !window.location.origin || window.location.origin === "null" ? "http://localhost:8000" : window.location.origin;

const EstadoCierre = { diaActual: "", gruposArmados: [], grupoSeleccionado: null };

function escapar(valor) {
  if (valor === null || valor === undefined) return "";
  return String(valor).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function formatoNumero(valor) {
  if (valor === null || valor === undefined || Number.isNaN(Number(valor))) return "—";
  return Number(valor).toLocaleString("es-BO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function formatoTaxa(valor) {
  if (valor === null || valor === undefined || Number.isNaN(Number(valor))) return "—";
  return Number(valor).toFixed(3).replace(/0+$/, "").replace(/\.$/, "").replace(".", ",");
}

function isoADiaDMY(iso) {
  if (!iso || !iso.includes("-")) return iso || "";
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}

function fechaHoyISO() {
  const ahora = new Date();
  const m = String(ahora.getMonth() + 1).padStart(2, "0");
  const d = String(ahora.getDate()).padStart(2, "0");
  return `${ahora.getFullYear()}-${m}-${d}`;
}

async function leerJsonRespuesta(res, mensajeError) {
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || data.error || mensajeError);
  return data;
}

function initModalConstruccion() {
  const modal = document.getElementById("modal-construccion");
  if (!modal) return;
  const cerrar = () => { modal.classList.add("hidden"); modal.classList.remove("flex"); };
  document.querySelectorAll(".puesto-en-construccion").forEach((card) => {
    card.addEventListener("click", () => {
      document.getElementById("modal-construccion-titulo").textContent = card.getAttribute("data-puesto") || "Puesto";
      document.getElementById("modal-construccion-desc").textContent = card.getAttribute("data-descripcion") || "";
      modal.classList.remove("hidden");
      modal.classList.add("flex");
    });
  });
  document.getElementById("btn-cerrar-modal-construccion")?.addEventListener("click", cerrar);
  document.getElementById("btn-modal-entendido")?.addEventListener("click", cerrar);
  modal.addEventListener("click", (e) => { if (e.target === modal) cerrar(); });
}

function actualizarEtiquetaDia() {
  const input = document.getElementById("cierre-dia-input");
  const badge = document.getElementById("cierre-dia-etiqueta");
  if (input && badge) badge.textContent = input.value ? `Día: ${isoADiaDMY(input.value)}` : "Sin día elegido";
}

function mostrarCargando(visible, texto = "Armando las cajas del día...") {
  const box = document.getElementById("cierre-cargando");
  const txt = document.getElementById("cierre-cargando-texto");
  const btnArmar = document.getElementById("btn-armar-todas");
  const btnVer = document.getElementById("btn-ver-grupos");
  if (txt) txt.textContent = texto;
  if (box) box.classList.toggle("hidden", !visible);
  if (btnArmar) btnArmar.disabled = visible;
  if (btnVer) btnVer.disabled = visible;
}

function mostrarError(mensaje) {
  const box = document.getElementById("cierre-error");
  if (!box) return;
  box.textContent = mensaje || "";
  box.classList.toggle("hidden", !mensaje);
}

function ocultarResultados() {
  ["cierre-resumen-cards", "cierre-preview-grupos", "cierre-vacio", "cierre-tabla-contenedor", "panel-detalle-grupo"]
    .forEach((id) => document.getElementById(id)?.classList.add("hidden"));
}

async function verGruposDelDia() {
  const diaDMY = isoADiaDMY(document.getElementById("cierre-dia-input")?.value);
  if (!diaDMY) return mostrarError("Elige primero una fecha para revisar qué grupos tuvieron movimiento.");

  mostrarError("");
  ocultarResultados();
  mostrarCargando(true, `Buscando grupos con movimiento del ${diaDMY}...`);
  try {
    const res = await fetch(`${API_BASE}/api/cierre/grupos?dia=${encodeURIComponent(diaDMY)}`);
    const data = await leerJsonRespuesta(res, "No se pudieron listar los grupos del día.");
    const grupos = data.grupos || [];
    if (grupos.length === 0) {
      document.getElementById("cierre-vacio").classList.remove("hidden");
      return;
    }
    const listaEl = document.getElementById("cierre-preview-lista");
    listaEl.innerHTML = grupos
      .map((g) => `<span class="px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700 text-xs font-semibold text-slate-200">${escapar(g.cliente)} <span class="text-slate-400 font-normal">(${g.pedidos_texto} pedidos${g.tiene_multimedia ? " · con fotos" : ""})</span></span>`)
      .join("");
    document.getElementById("cierre-preview-grupos").classList.remove("hidden");
  } catch (err) {
    mostrarError(`No se pudo consultar el día: ${err.message}`);
  } finally {
    mostrarCargando(false);
  }
}

async function armarTodasLasCajas() {
  const diaDMY = isoADiaDMY(document.getElementById("cierre-dia-input")?.value);
  if (!diaDMY) return mostrarError("Elige primero una fecha para armar las cajas.");

  EstadoCierre.diaActual = diaDMY;
  EstadoCierre.grupoSeleccionado = null;
  mostrarError("");
  ocultarResultados();
  mostrarCargando(true, `Armando todas las cajas del ${diaDMY}...`);
  try {
    const res = await fetch(`${API_BASE}/api/cierre/armar`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dia: diaDMY }),
    });
    const data = await leerJsonRespuesta(res, "No se pudieron armar las cajas del día.");
    EstadoCierre.gruposArmados = data.grupos || [];
    if (EstadoCierre.gruposArmados.length === 0) {
      document.getElementById("cierre-vacio").classList.remove("hidden");
      return;
    }
    document.getElementById("stat-total-grupos").textContent = data.total_grupos ?? EstadoCierre.gruposArmados.length;
    document.getElementById("stat-grupos-verdes").textContent = data.grupos_sin_dudas ?? 0;
    document.getElementById("stat-grupos-dudas").textContent = data.grupos_con_dudas ?? 0;
    document.getElementById("cierre-resumen-cards").classList.remove("hidden");
    renderizarTablaGrupos();
    document.getElementById("cierre-tabla-contenedor").classList.remove("hidden");
  } catch (err) {
    mostrarError(`Ocurrió un problema al armar las cajas: ${err.message}`);
  } finally {
    mostrarCargando(false);
  }
}

function renderizarTablaGrupos() {
  const tbody = document.getElementById("cierre-tabla-body");
  tbody.innerHTML = "";
  EstadoCierre.gruposArmados.forEach((grupo, idx) => {
    const sinDudas = (grupo.cantidad_dudas || 0) === 0;
    const tr = document.createElement("tr");
    const sel = EstadoCierre.grupoSeleccionado && EstadoCierre.grupoSeleccionado.cliente === grupo.cliente;
    tr.className = `fila-grupo ${sel ? "seleccionada" : ""}`;
    const badgeEstado = sinDudas
      ? `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">🟢 Listo</span>`
      : `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-amber-500/15 text-amber-300 border border-amber-500/40">🟡 Revisar</span>`;
    const badgeDudas = sinDudas
      ? `<span class="font-bold text-emerald-400">0</span>`
      : `<span class="px-2.5 py-0.5 rounded-lg bg-amber-500/15 text-amber-300 font-bold text-xs">${grupo.cantidad_dudas}</span>`;
    tr.innerHTML = `
      <td class="py-3.5 px-4 whitespace-nowrap">${badgeEstado}</td>
      <td class="py-3.5 px-4"><div class="font-bold text-white">${escapar(grupo.cliente)}</div><div class="text-[11px] text-slate-400">${grupo.con_multimedia ? "Con fotos de Pix" : "Solo texto del chat"}</div></td>
      <td class="py-3.5 px-4 text-right font-mono font-semibold text-slate-100 whitespace-nowrap">${formatoNumero(grupo.total_enviamos_bs)} Bs</td>
      <td class="py-3.5 px-4 text-right font-mono font-bold text-emerald-400 whitespace-nowrap">${formatoNumero(grupo.saldo_final)} Bs</td>
      <td class="py-3.5 px-4 text-center whitespace-nowrap">${badgeDudas}</td>
    `;
    tr.addEventListener("click", () => seleccionarGrupo(idx));
    tbody.appendChild(tr);
  });
}

function seleccionarGrupo(indice) {
  const grupo = EstadoCierre.gruposArmados[indice];
  if (!grupo) return;
  EstadoCierre.grupoSeleccionado = grupo;
  renderizarTablaGrupos();

  const panel = document.getElementById("panel-detalle-grupo");
  const sinDudas = (grupo.cantidad_dudas || 0) === 0;
  document.getElementById("detalle-semaforo").textContent = sinDudas ? "🟢" : "🟡";
  document.getElementById("detalle-cliente").textContent = grupo.cliente;
  document.getElementById("detalle-subtitulo").textContent = `Día ${grupo.dia} · ${grupo.con_multimedia ? "Con fotos de comprobantes Pix" : "Desde el texto del chat"}`;

  const btnExcel = document.getElementById("btn-bajar-excel");
  if (grupo.excel_nombre) {
    btnExcel.href = `${API_BASE}/api/cierre/excel?dia=${encodeURIComponent(grupo.dia)}&archivo=${encodeURIComponent(grupo.excel_nombre)}`;
    btnExcel.classList.remove("opacity-40", "pointer-events-none");
  } else {
    btnExcel.href = "#";
    btnExcel.classList.add("opacity-40", "pointer-events-none");
  }

  document.getElementById("detalle-total-bs").textContent = `${formatoNumero(grupo.total_enviamos_bs)} Bs`;
  document.getElementById("detalle-total-brl").textContent = `R$ ${formatoNumero(grupo.total_enviou_brl)}`;
  document.getElementById("detalle-saldo-ayer").textContent = grupo.saldo_ayer !== null && grupo.saldo_ayer !== undefined ? `${formatoNumero(grupo.saldo_ayer)} Bs` : "Sin dato";
  document.getElementById("detalle-saldo-ayer-origen").textContent = grupo.saldo_ayer_origen ? `Último cierre: ${grupo.saldo_ayer_origen}` : "";
  document.getElementById("detalle-saldo-final").textContent = `${formatoNumero(grupo.saldo_final)} Bs`;

  const dudas = grupo.por_confirmar || [];
  document.getElementById("detalle-count-dudas").textContent = dudas.length;
  const listaDudasEl = document.getElementById("detalle-lista-dudas");
  listaDudasEl.innerHTML = dudas.length === 0
    ? `<div class="bg-emerald-950/50 border border-emerald-500/40 rounded-xl p-3.5 text-xs text-emerald-200 font-medium">🟢 Sin dudas por confirmar. No se encontraron avisos pendientes en este grupo.</div>`
    : dudas.map((d) => {
        const meta = [];
        if (d.hora) meta.push(`Hora: ${escapar(d.hora)}`);
        if (d.monto !== null && d.monto !== undefined) meta.push(`Monto: ${formatoNumero(d.monto)} Bs`);
        if (d.archivo_foto) meta.push(`Foto: ${escapar(d.archivo_foto)}`);
        return `<div class="bg-amber-950/30 border border-amber-500/35 rounded-xl p-3 space-y-1"><p class="text-xs font-semibold text-amber-100">${escapar(d.motivo)}</p>${meta.length ? `<p class="text-[11px] text-amber-300/90 font-mono">${meta.join(" · ")}</p>` : ""}</div>`;
      }).join("");

  const bloquesBody = document.getElementById("detalle-bloques-body");
  const bloques = grupo.bloques || [];
  bloquesBody.innerHTML = bloques.length === 0
    ? `<tr><td colspan="5" class="py-3 px-3 text-center text-slate-500">Sin bloques con pedidos en texto.</td></tr>`
    : bloques.map((b) => `<tr><td class="py-2 px-3 font-bold text-white">${formatoTaxa(b.taxa)}${b.nota ? ` <span class="text-[10px] text-slate-400">(${escapar(b.nota)})</span>` : ""}</td><td class="py-2 px-3 text-right text-slate-300">${b.pedidos}</td><td class="py-2 px-3 text-right font-mono text-slate-200">${formatoNumero(b.total_enviamos_bs)}</td><td class="py-2 px-3 text-right font-mono text-sky-300">${formatoNumero(b.total_enviou_brl)}</td><td class="py-2 px-3 text-right font-mono font-semibold text-emerald-300">${formatoNumero(b.saldo_bloque)}</td></tr>`).join("");

  const inputReal = document.getElementById("input-comparar-real");
  if (inputReal) inputReal.value = "";
  const compBox = document.getElementById("detalle-comparacion-resultado");
  if (grupo.comparacion) {
    renderizarComparacion(grupo.comparacion);
  } else {
    compBox.classList.add("hidden");
    compBox.innerHTML = "";
  }
  panel.classList.remove("hidden");
  panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function renderizarComparacion(comp) {
  const box = document.getElementById("detalle-comparacion-resultado");
  const banner = comp.cuadra
    ? `<div class="bg-emerald-950/60 border border-emerald-500/40 rounded-xl p-3 text-xs text-emerald-200 font-bold">🟢 Cuadra exacto contra tu Excel (${escapar(comp.archivo_real)}). Diferencia total: ${formatoNumero(comp.diferencia_total)} Bs.</div>`
    : `<div class="bg-amber-950/50 border border-amber-500/40 rounded-xl p-3 text-xs text-amber-200"><strong>🟡 Hay diferencia contra tu Excel (${escapar(comp.archivo_real)}):</strong> tu caja ${formatoNumero(comp.saldo_final_real)} Bs · programa ${formatoNumero(comp.saldo_final_prog)} Bs · diferencia <strong>${formatoNumero(comp.diferencia_total)} Bs</strong>.</div>`;
  const filas = (comp.por_bloque || []).map((b) => `<tr class="${b.cuadra ? "text-emerald-200" : "text-amber-200"}"><td class="py-1.5 px-2 font-bold">${formatoTaxa(b.taxa)}</td><td class="py-1.5 px-2 text-right font-mono">${formatoNumero(b.enviamos_real)} / ${formatoNumero(b.enviamos_prog)}</td><td class="py-1.5 px-2 text-right font-mono">${formatoNumero(b.enviou_real)} / ${formatoNumero(b.enviou_prog)}</td><td class="py-1.5 px-2 text-right font-mono font-bold">${formatoNumero(b.diferencia_saldo)}</td></tr>`).join("");
  box.innerHTML = `${banner}<div class="overflow-x-auto"><table class="w-full text-[11px] border-collapse"><thead><tr class="text-slate-400 border-b border-slate-800"><th class="py-1.5 px-2 text-left">Precio</th><th class="py-1.5 px-2 text-right">Bs (tú / prog.)</th><th class="py-1.5 px-2 text-right">Pix R$ (tú / prog.)</th><th class="py-1.5 px-2 text-right">Dif. saldo</th></tr></thead><tbody class="divide-y divide-slate-800/70">${filas}</tbody></table></div>`;
  box.classList.remove("hidden");
}

async function compararConReal() {
  const grupo = EstadoCierre.grupoSeleccionado;
  const fileInput = document.getElementById("input-comparar-real");
  const btn = document.getElementById("btn-comparar-real");
  if (!grupo) return;
  if (!fileInput?.files?.[0]) return mostrarError("Elige primero el archivo Excel (.xlsx) hecho a mano para comparar.");

  mostrarError("");
  btn.disabled = true;
  const txtOrig = btn.textContent;
  btn.textContent = "Comparando...";
  try {
    const fd = new FormData();
    fd.append("dia", grupo.dia);
    fd.append("cliente", grupo.cliente);
    fd.append("archivo_real", fileInput.files[0]);
    const res = await fetch(`${API_BASE}/api/cierre/comparar`, { method: "POST", body: fd });
    const data = await leerJsonRespuesta(res, "No se pudo comparar con tu Excel.");
    if (data.comparacion) {
      grupo.comparacion = data.comparacion;
      renderizarComparacion(data.comparacion);
    }
  } catch (err) {
    mostrarError(`No se pudo comparar: ${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = txtOrig;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initModalConstruccion();
  const inputDia = document.getElementById("cierre-dia-input");
  if (!inputDia) return;
  if (!inputDia.value) inputDia.value = fechaHoyISO();
  actualizarEtiquetaDia();
  inputDia.addEventListener("change", actualizarEtiquetaDia);
  document.getElementById("btn-armar-todas")?.addEventListener("click", armarTodasLasCajas);
  document.getElementById("btn-ver-grupos")?.addEventListener("click", verGruposDelDia);
  document.getElementById("btn-cerrar-detalle")?.addEventListener("click", () => {
    document.getElementById("panel-detalle-grupo").classList.add("hidden");
    EstadoCierre.grupoSeleccionado = null;
    renderizarTablaGrupos();
  });
  document.getElementById("btn-comparar-real")?.addEventListener("click", compararConReal);
});

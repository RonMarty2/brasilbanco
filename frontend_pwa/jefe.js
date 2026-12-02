"use strict";

/*
 * TABLERO DEL JEFE — Lógica de pantalla (frontend_pwa/jefe.js)
 * Consume las rutas /api/jefe/resumen y /api/jefe/dias.
 * Solo muestra información: no envía mensajes, no paga ni entra a bancos.
 */

const API_BASE = (window.location.protocol === "file:" || !window.location.origin || window.location.origin === "null")
  ? "http://localhost:8000"
  : window.location.origin;

const EstadoTablero = {
  fechaActual: "",
  resumen: null,
  filtroColor: "todos",
  textoBusqueda: "",
  diasDisponibles: []
};

function escapeHtml(valor) {
  if (valor === null || valor === undefined) return "";
  return String(valor)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function fechaHoyLocal() {
  const ahora = new Date();
  const anio = ahora.getFullYear();
  const mes = String(ahora.getMonth() + 1).padStart(2, "0");
  const dia = String(ahora.getDate()).padStart(2, "0");
  return `${anio}-${mes}-${dia}`;
}

function formatearFechaHumana(fechaIso) {
  if (!fechaIso || !/^\d{4}-\d{2}-\d{2}$/.test(fechaIso)) return fechaIso || "";
  const [anio, mes, dia] = fechaIso.split("-");
  return `${dia}/${mes}/${anio}`;
}

function formatearHoraCorta(marca) {
  if (!marca) return "";
  const texto = String(marca).trim();
  const coincidencia = texto.match(/(\d{2}:\d{2})/);
  return coincidencia ? coincidencia[1] : texto;
}

function formatearMonto(valor, prefijo = "Bs") {
  const numero = Number(valor || 0);
  const abs = Math.abs(numero);
  const fijo = abs.toFixed(2);
  const [entero, decimal] = fijo.split(".");
  const enteroConMiles = entero.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  const signo = numero < 0 ? "-" : "";
  return `${signo}${prefijo} ${enteroConMiles},${decimal}`;
}

function etiquetaPlanilla(tipo) {
  const mapa = {
    CAIXA: "CAIXA",
    HOJA_CLIENTE: "Hoja por cliente",
    SIN_DEFINIR: "Planilla"
  };
  return mapa[String(tipo || "").toUpperCase()] || String(tipo || "Planilla");
}

function estilosSemaforo(color) {
  if (color === "rojo") {
    return {
      icono: "🔴",
      etiqueta: "Con alerta",
      borde: "border-rose-500/50",
      badge: "bg-rose-500/15 text-rose-300 border-rose-500/40"
    };
  }
  if (color === "amarillo") {
    return {
      icono: "🟡",
      etiqueta: "Por revisar",
      borde: "border-amber-500/40",
      badge: "bg-amber-500/15 text-amber-300 border-amber-500/40"
    };
  }
  return {
    icono: "🟢",
    etiqueta: "Cerrado",
    borde: "border-emerald-500/35",
    badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
  };
}

async function consultarSistema(ruta) {
  const headers = new Headers();
  const token = localStorage.getItem("remesas_token");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const resp = await fetch(`${API_BASE}${ruta}`, { headers });
  const datos = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(datos.detail || "No se pudo cargar la información del día.");
  }
  return datos;
}

function mostrarError(mensaje) {
  const banner = document.getElementById("banner-error");
  if (!banner) return;
  if (!mensaje) {
    banner.textContent = "";
    banner.classList.add("hidden");
    return;
  }
  banner.textContent = mensaje;
  banner.classList.remove("hidden");
}

function pintarTotales(resumen) {
  const tot = resumen.totales || {};
  const sem = tot.semaforo || { verde: 0, amarillo: 0, rojo: 0 };
  const moneda = resumen.moneda || "Bs";

  const elGrupos = document.getElementById("kpi-grupos-movimiento");
  const elCierres = document.getElementById("kpi-grupos-cierres");
  const elFavor = document.getElementById("kpi-saldo-favor");
  const elContra = document.getElementById("kpi-saldo-contra");
  const elNeto = document.getElementById("kpi-saldo-neto");
  const elNetoDet = document.getElementById("kpi-saldo-neto-detalle");
  const elDudas = document.getElementById("kpi-dudas");
  const elRep = document.getElementById("kpi-repetidos");

  if (elGrupos) elGrupos.textContent = String(tot.grupos_con_movimiento || 0);
  if (elCierres) {
    const cerr = tot.grupos_cerrados || 0;
    const pend = tot.grupos_pendientes || 0;
    elCierres.textContent = `${cerr} cerrado${cerr === 1 ? "" : "s"} · ${pend} pendiente${pend === 1 ? "" : "s"}`;
  }
  if (elFavor) elFavor.textContent = formatearMonto(tot.saldo_a_favor_total || 0, moneda);
  if (elContra) elContra.textContent = formatearMonto(tot.saldo_en_contra_total || 0, moneda);

  const neto = Number(tot.saldo_neto_total || 0);
  if (elNeto) {
    elNeto.textContent = formatearMonto(Math.abs(neto), moneda);
    elNeto.className = neto > 0
      ? "text-lg font-extrabold text-emerald-400 mt-1"
      : neto < 0
        ? "text-lg font-extrabold text-rose-400 mt-1"
        : "text-lg font-extrabold text-slate-200 mt-1";
  }
  if (elNetoDet) {
    elNetoDet.textContent = neto > 0
      ? "Total a favor"
      : neto < 0
        ? "Total en contra"
        : "Cuadrado";
  }

  if (elDudas) elDudas.textContent = String(tot.total_dudas || 0);
  if (elRep) elRep.textContent = String(tot.total_comprobantes_repetidos || 0);

  const cTodos = document.getElementById("count-todos");
  const cRojo = document.getElementById("count-rojo");
  const cAmarillo = document.getElementById("count-amarillo");
  const cVerde = document.getElementById("count-verde");
  if (cTodos) cTodos.textContent = String(tot.total_grupos || 0);
  if (cRojo) cRojo.textContent = String(sem.rojo || 0);
  if (cAmarillo) cAmarillo.textContent = String(sem.amarillo || 0);
  if (cVerde) cVerde.textContent = String(sem.verde || 0);
}

function pintarAvisosRepetidos(avisos) {
  const panel = document.getElementById("panel-repetidos");
  const lista = document.getElementById("lista-repetidos");
  const badge = document.getElementById("badge-total-repetidos");
  if (!panel || !lista || !badge) return;

  if (!avisos || avisos.length === 0) {
    panel.classList.add("hidden");
    lista.innerHTML = "";
    return;
  }

  badge.textContent = String(avisos.length);
  lista.innerHTML = avisos.map((av) => {
    const montoTxt = av.monto !== null && av.monto !== undefined
      ? ` · ${escapeHtml(formatearMonto(av.monto, av.moneda || "R$"))}`
      : "";
    return `
      <div class="bg-slate-950/70 border border-rose-500/30 rounded-xl px-3 py-2 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
        <div>
          <span class="font-bold text-rose-200">${escapeHtml(av.grupo)}</span>
          <span class="text-slate-300">${montoTxt}</span>
          <p class="text-slate-300 mt-0.5">${escapeHtml(av.detalle || "Comprobante repetido")}</p>
        </div>
        <span class="text-[11px] text-rose-300 shrink-0">Ref: ${escapeHtml(av.id_comprobante || "-")}</span>
      </div>
    `;
  }).join("");
  panel.classList.remove("hidden");
}

function pintarArchivosConError(errores) {
  const banner = document.getElementById("banner-archivos-error");
  if (!banner) return;
  if (!errores || errores.length === 0) {
    banner.classList.add("hidden");
    banner.textContent = "";
    return;
  }
  const n = errores.length;
  banner.textContent = `Atención: ${n} cierre${n === 1 ? "" : "s"} de este día no se ${n === 1 ? "pudo" : "pudieron"} leer. Pide al equipo revisar el guardado de ese día.`;
  banner.classList.remove("hidden");
}

function renderTarjetaGrupo(g) {
  const sem = estilosSemaforo(g.semaforo);
  const moneda = g.moneda || "Bs";

  let saldoHtml = `<span class="text-slate-300 font-bold">${escapeHtml(formatearMonto(0, moneda))}</span> <span class="text-[11px] text-slate-400">(cuadrado)</span>`;
  if (g.sentido_saldo === "a_favor") {
    saldoHtml = `<span class="text-emerald-400 font-extrabold">${escapeHtml(formatearMonto(g.saldo_a_favor, moneda))}</span> <span class="text-[11px] text-emerald-300/80">(a favor)</span>`;
  } else if (g.sentido_saldo === "en_contra") {
    saldoHtml = `<span class="text-rose-400 font-extrabold">${escapeHtml(formatearMonto(g.saldo_en_contra, moneda))}</span> <span class="text-[11px] text-rose-300/80">(en contra)</span>`;
  }

  const badgeCierre = g.cerrado
    ? `<span class="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">Caja cerrada</span>`
    : `<span class="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">Falta cerrar</span>`;

  const badgeEjemplo = g.es_ejemplo
    ? `<span class="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-sky-500/15 text-sky-300 border border-sky-500/30">Ejemplo</span>`
    : "";

  const metaPartes = [etiquetaPlanilla(g.tipo_planilla)];
  if (g.responsable) metaPartes.push(`Armó: ${g.responsable}`);
  const hora = formatearHoraCorta(g.actualizado_en);
  if (hora) metaPartes.push(`Hora: ${hora}`);

  const bloqueDudas = g.cantidad_dudas > 0
    ? `
      <div class="mt-2.5 bg-amber-950/40 border border-amber-500/30 rounded-xl p-2.5 text-xs">
        <p class="font-semibold text-amber-300">Dudas por confirmar (${g.cantidad_dudas})</p>
        ${g.dudas && g.dudas.length > 0
          ? `<ul class="list-disc list-inside text-amber-100/90 mt-1 space-y-0.5">${g.dudas.map((d) => `<li>${escapeHtml(d)}</li>`).join("")}</ul>`
          : `<p class="text-amber-100/80 mt-0.5">Hay puntos marcados para revisar en esta caja.</p>`}
      </div>
    `
    : "";

  const bloqueRepetidos = g.cantidad_repetidos > 0
    ? `
      <div class="mt-2.5 bg-rose-950/45 border border-rose-500/35 rounded-xl p-2.5 text-xs">
        <p class="font-semibold text-rose-300">Comprobantes repetidos (${g.cantidad_repetidos})</p>
        <ul class="list-disc list-inside text-rose-100/90 mt-1 space-y-0.5">
          ${(g.avisos_repetidos || []).map((av) => {
            const monto = av.monto !== null && av.monto !== undefined
              ? `${formatearMonto(av.monto, av.moneda || "R$")} — `
              : "";
            return `<li>${escapeHtml(monto + (av.detalle || "Comprobante repetido"))} (Ref: ${escapeHtml(av.id_comprobante || "-")})</li>`;
          }).join("")}
        </ul>
      </div>
    `
    : "";

  return `
    <article class="bg-slate-900 border ${sem.borde} rounded-2xl p-4 shadow-sm">
      <div class="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
        <div class="space-y-1">
          <div class="flex flex-wrap items-center gap-2">
            <span class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold border ${sem.badge}">
              <span>${sem.icono}</span>
              <span>${escapeHtml(g.semaforo_texto || sem.etiqueta)}</span>
            </span>
            <h3 class="text-sm font-bold text-white">${escapeHtml(g.grupo)}</h3>
            ${badgeCierre}
            ${badgeEjemplo}
          </div>
          <p class="text-[11px] text-slate-400">${escapeHtml(metaPartes.join(" · "))}</p>
        </div>

        <div class="sm:text-right">
          <p class="text-[11px] text-slate-400">Saldo del grupo</p>
          <p class="text-base">${saldoHtml}</p>
        </div>
      </div>

      <div class="mt-3 pt-2.5 border-t border-slate-800/90 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-300">
        <span>Movimientos: <strong class="text-white">${Number(g.movimientos || 0)}</strong></span>
        <span>Recibido: <strong class="text-slate-100">${escapeHtml(formatearMonto(g.total_reales || 0, "R$"))}</strong></span>
        <span>Pagado: <strong class="text-slate-100">${escapeHtml(formatearMonto(g.total_bolivianos || 0, moneda))}</strong></span>
        <span>Dudas: <strong class="${g.cantidad_dudas > 0 ? "text-amber-300" : "text-slate-400"}">${Number(g.cantidad_dudas || 0)}</strong></span>
        <span>Repetidos: <strong class="${g.cantidad_repetidos > 0 ? "text-rose-300" : "text-slate-400"}">${Number(g.cantidad_repetidos || 0)}</strong></span>
      </div>

      ${bloqueDudas}
      ${bloqueRepetidos}
    </article>
  `;
}

function pintarGrupos() {
  const contenedor = document.getElementById("lista-grupos");
  const vacioEl = document.getElementById("estado-vacio");
  if (!contenedor || !vacioEl) return;

  const resumen = EstadoTablero.resumen;
  if (!resumen || resumen.vacio || !resumen.grupos || resumen.grupos.length === 0) {
    contenedor.innerHTML = "";
    vacioEl.classList.remove("hidden");
    return;
  }

  vacioEl.classList.add("hidden");
  const filtroColor = EstadoTablero.filtroColor;
  const busqueda = EstadoTablero.textoBusqueda.trim().toLowerCase();

  const filtrados = resumen.grupos.filter((g) => {
    if (filtroColor !== "todos" && g.semaforo !== filtroColor) return false;
    if (busqueda && !String(g.grupo || "").toLowerCase().includes(busqueda)) return false;
    return true;
  });

  if (filtrados.length === 0) {
    contenedor.innerHTML = `
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 text-center text-xs text-slate-400">
        Ningún grupo coincide con ese filtro en este día.
      </div>
    `;
    return;
  }

  contenedor.innerHTML = filtrados.map(renderTarjetaGrupo).join("");
}

function actualizarEstiloFiltrosSemaforo() {
  document.querySelectorAll(".filtro-sem").forEach((btn) => {
    const activo = btn.dataset.color === EstadoTablero.filtroColor;
    if (activo) {
      btn.classList.remove("bg-slate-900", "text-slate-300", "border-slate-700");
      btn.classList.add("bg-emerald-500/20", "text-emerald-300", "border-emerald-500/40");
    } else {
      btn.classList.remove("bg-emerald-500/20", "text-emerald-300", "border-emerald-500/40");
      btn.classList.add("bg-slate-900", "text-slate-300", "border-slate-700");
    }
  });
}

function pintarDiasRapidos() {
  const barra = document.getElementById("barra-dias");
  const lista = document.getElementById("lista-dias-rapidos");
  if (!barra || !lista) return;

  if (!EstadoTablero.diasDisponibles || EstadoTablero.diasDisponibles.length === 0) {
    barra.classList.add("hidden");
    return;
  }

  barra.classList.remove("hidden");
  lista.innerHTML = EstadoTablero.diasDisponibles.slice(0, 7).map((d) => {
    const activo = d.fecha === EstadoTablero.fechaActual;
    const clase = activo
      ? "bg-emerald-500/20 text-emerald-300 border-emerald-500/40"
      : "bg-slate-950 text-slate-300 border-slate-700 hover:border-slate-500";
    return `
      <button type="button" data-fecha="${escapeHtml(d.fecha)}" class="btn-dia-rapido shrink-0 px-2.5 py-1 rounded-lg border text-[11px] font-medium transition ${clase}">
        ${escapeHtml(formatearFechaHumana(d.fecha))} (${Number(d.grupos || 0)})
      </button>
    `;
  }).join("");

  lista.querySelectorAll(".btn-dia-rapido").forEach((btn) => {
    btn.addEventListener("click", () => {
      const f = btn.dataset.fecha;
      if (f) cargarDia(f);
    });
  });
}

async function cargarDiasDisponibles() {
  try {
    const data = await consultarSistema("/api/jefe/dias");
    EstadoTablero.diasDisponibles = Array.isArray(data.dias) ? data.dias : [];
    pintarDiasRapidos();
  } catch (_) {
    /* Si todavía no hay días guardados, el selector de fecha sigue disponible. */
  }
}

async function cargarDia(fecha) {
  const fechaElegida = fecha || fechaHoyLocal();
  EstadoTablero.fechaActual = fechaElegida;

  const inputFecha = document.getElementById("filtro-fecha");
  if (inputFecha && inputFecha.value !== fechaElegida) {
    inputFecha.value = fechaElegida;
  }

  const cargandoEl = document.getElementById("estado-cargando");
  const listaEl = document.getElementById("lista-grupos");
  const vacioEl = document.getElementById("estado-vacio");

  mostrarError("");
  if (cargandoEl) cargandoEl.classList.remove("hidden");
  if (listaEl) listaEl.innerHTML = "";
  if (vacioEl) vacioEl.classList.add("hidden");

  try {
    const data = await consultarSistema(`/api/jefe/resumen?fecha=${encodeURIComponent(fechaElegida)}`);
    EstadoTablero.resumen = data;
    pintarTotales(data);
    pintarAvisosRepetidos(data.avisos_repetidos || []);
    pintarArchivosConError(data.archivos_con_error || []);
    pintarGrupos();
    pintarDiasRapidos();
  } catch (err) {
    mostrarError("No se pudo cargar el resumen de este día. Revisa tu conexión e intenta de nuevo.");
  } finally {
    if (cargandoEl) cargandoEl.classList.add("hidden");
  }
}

function iniciarTablero() {
  const inputFecha = document.getElementById("filtro-fecha");
  const btnHoy = document.getElementById("btn-hoy");
  const btnActualizar = document.getElementById("btn-actualizar");
  const inputBuscar = document.getElementById("buscar-grupo");

  const params = new URLSearchParams(window.location.search);
  const fechaInicial = /^\d{4}-\d{2}-\d{2}$/.test(params.get("fecha") || "")
    ? params.get("fecha")
    : fechaHoyLocal();

  if (inputFecha) {
    inputFecha.value = fechaInicial;
    inputFecha.addEventListener("change", () => {
      if (inputFecha.value) cargarDia(inputFecha.value);
    });
  }

  if (btnHoy) {
    btnHoy.addEventListener("click", () => cargarDia(fechaHoyLocal()));
  }

  if (btnActualizar) {
    btnActualizar.addEventListener("click", () => {
      cargarDiasDisponibles();
      cargarDia((inputFecha && inputFecha.value) || fechaHoyLocal());
    });
  }

  if (inputBuscar) {
    inputBuscar.addEventListener("input", () => {
      EstadoTablero.textoBusqueda = inputBuscar.value || "";
      pintarGrupos();
    });
  }

  document.querySelectorAll(".filtro-sem").forEach((btn) => {
    btn.addEventListener("click", () => {
      EstadoTablero.filtroColor = btn.dataset.color || "todos";
      actualizarEstiloFiltrosSemaforo();
      pintarGrupos();
    });
  });

  cargarDiasDisponibles();
  cargarDia(fechaInicial);
}

document.addEventListener("DOMContentLoaded", iniciarTablero);

"use strict";

/* Pantalla de Conferencia: Pix del día (Bass), Extracto Banco do Brasil, Abiertos y CSV genérico.
   Solo lectura y propuestas para revisión humana; nunca envía mensajes ni entra a bancos. */

const API_BASE = (window.location.protocol === "file:" || !window.location.origin || window.location.origin === "null")
  ? "http://localhost:8000"
  : window.location.origin;

const PixState = {
  fechasDisponibles: [],
  diasDisponibles: [],
  diaItems: [],
  diaActual: null,
  revisionManual: {},
  abiertosData: null,
  mostrarTodosAbiertos: false,
  bbData: null,
  mostrarTodosBB: false,
  csvItems: []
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

function fmtReales(num) {
  const n = Number(num || 0);
  return "R$ " + n.toLocaleString("es-BO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function normalizarMontoInput(txt) {
  if (!txt) return null;
  let s = String(txt).replace(/R\$/gi, "").replace(/\s+/g, "").trim();
  if (!s) return null;
  if (s.includes(",") && s.includes(".")) {
    if (s.lastIndexOf(",") > s.lastIndexOf(".")) {
      s = s.replace(/\./g, "").replace(",", ".");
    } else {
      s = s.replace(/,/g, "");
    }
  } else if (s.includes(",")) {
    if ((s.match(/,/g) || []).length === 1) {
      s = s.replace(",", ".");
    } else {
      s = s.replace(/,/g, "");
    }
  } else if (s.includes(".")) {
    if (/^\d{1,3}(?:\.\d{3})+$/.test(s)) {
      s = s.replace(/\./g, "");
    } else if ((s.match(/\./g) || []).length > 1) {
      const partes = s.split(".");
      const ult = partes[partes.length - 1];
      s = (ult.length === 1 || ult.length === 2)
        ? partes.slice(0, -1).join("") + "." + ult
        : partes.join("");
    }
  }
  const v = parseFloat(s);
  return Number.isFinite(v) ? v : null;
}

function mostrarAviso(texto, tipo = "info") {
  const box = document.getElementById("toast-box");
  if (!box) return;
  const estilos = {
    ok: "bg-emerald-950 border-emerald-500/50 text-emerald-200",
    alerta: "bg-amber-950 border-amber-500/50 text-amber-200",
    error: "bg-rose-950 border-rose-500/50 text-rose-200",
    info: "bg-slate-900 border-slate-700 text-slate-200"
  };
  const el = document.createElement("div");
  el.className = `px-3.5 py-2.5 rounded-xl border text-xs font-medium shadow-xl ${estilos[tipo] || estilos.info}`;
  el.textContent = texto;
  box.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

async function pedirDatos(ruta, opciones = {}) {
  const token = localStorage.getItem("remesas_token");
  const headers = new Headers(opciones.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const resp = await fetch(`${API_BASE}${ruta}`, { ...opciones, headers });
  const datos = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(datos.detail || datos.error || "No se pudo completar la consulta.");
  }
  return datos;
}

function badgeSeguridad(seg) {
  const mapa = {
    ALTA: ["Seguridad alta", "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"],
    MEDIA: ["Seguridad media", "bg-amber-500/15 text-amber-300 border-amber-500/40"],
    BAJA: ["Revisar (dudoso)", "bg-orange-500/15 text-orange-300 border-orange-500/40"],
    SIN_PROPUESTA: ["Sin propuesta", "bg-slate-800 text-slate-300 border-slate-700"]
  };
  const [label, cls] = mapa[seg] || mapa.SIN_PROPUESTA;
  return `<span class="inline-flex px-2 py-0.5 rounded-md border text-[10px] font-semibold ${cls}">${label}</span>`;
}

function badgeConferencia(estadoConf) {
  if (estadoConf === "NO ENTRÓ") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-rose-950 text-rose-300 border border-rose-500/50 text-[10px] font-bold">NO ENTRÓ</span>`;
  }
  if (estadoConf === "DUPLICADO") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-fuchsia-950 text-fuchsia-300 border border-fuchsia-500/50 text-[10px] font-bold">DUPLICADO</span>`;
  }
  if (estadoConf === "POR CONFIRMAR") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-amber-950 text-amber-300 border border-amber-500/50 text-[10px] font-bold">POR CONFIRMAR</span>`;
  }
  return `<span class="inline-flex px-2 py-0.5 rounded-md bg-emerald-950/70 text-emerald-300 border border-emerald-700/50 text-[10px] font-semibold">Válido</span>`;
}

function badgeEstadoCobro(estado, etiqueta) {
  const et = (etiqueta || "").trim();
  if (estado === "NO_ENTRO") {
    return badgeConferencia("NO ENTRÓ");
  }
  if (estado === "DUPLICADO") {
    return badgeConferencia("DUPLICADO");
  }
  if (estado === "POR_CONFIRMAR") {
    return badgeConferencia("POR CONFIRMAR");
  }
  if (estado === "COBRADO") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-700/60 text-[10px] font-semibold">Anotado: ${escapeHtml(et || "Sí")}</span>`;
  }
  if (estado === "VERIF") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-purple-950 text-purple-300 border border-purple-700/60 text-[10px] font-semibold">Revisión (${escapeHtml(et || "verif")})</span>`;
  }
  if (estado === "INTERNO") {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-slate-800 text-slate-300 border border-slate-700 text-[10px] font-semibold">Interno (${escapeHtml(et)})</span>`;
  }
  if (et) {
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-700/60 text-[10px] font-semibold">Ya en hoja: ${escapeHtml(et)}</span>`;
  }
  return `<span class="inline-flex px-2 py-0.5 rounded-md bg-amber-950 text-amber-300 border border-amber-700/60 text-[10px] font-semibold">Abierto</span>`;
}

/* Inicialización y pestañas */

function initTabs() {
  const tabs = document.querySelectorAll(".pix-tab");
  const panels = document.querySelectorAll(".pix-panel");
  tabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-target");
      tabs.forEach((t) => {
        const activo = t === btn;
        t.classList.toggle("bg-emerald-500/20", activo);
        t.classList.toggle("text-emerald-300", activo);
        t.classList.toggle("border-emerald-500/40", activo);
        t.classList.toggle("bg-slate-900", !activo);
        t.classList.toggle("text-slate-300", !activo);
        t.classList.toggle("border-slate-800", !activo);
      });
      panels.forEach((p) => p.classList.toggle("hidden", p.id !== target));

      if (target === "panel-abiertos" && !PixState.abiertosData) {
        cargarAbiertos();
      }
    });
  });
}

async function cargarResumenInicial() {
  const badge = document.getElementById("badge-resumen-carga");
  try {
    const res = await pedirDatos("/api/pix/resumen");
    PixState.diasDisponibles = res.dias_disponibles || [];
    PixState.fechasDisponibles = res.fechas_disponibles || [];
    if (badge) {
      const extTxt = res.envios_extension_bb ? ` · ${res.envios_extension_bb} envío(s) navegador` : "";
      badge.textContent = `${res.archivos_bass} días Bass · ${res.total_abiertos_pix} abiertos Pix · ${res.total_depositos_bb} dep. BB${extTxt}`;
    }

    const selDia = document.getElementById("dia-select");
    const selBuscar = document.getElementById("buscar-fecha");
    const selAbDia = document.getElementById("abiertos-dia-select");

    const fechasInv = PixState.fechasDisponibles.length
      ? PixState.fechasDisponibles.slice().reverse()
      : PixState.diasDisponibles.slice().reverse().map((d) => ({
          valor: String(d),
          etiqueta: `Día ${String(d).padStart(2, "0")}`,
          archivo: ""
        }));

    if (selDia) {
      if (fechasInv.length) {
        selDia.innerHTML = fechasInv
          .map((f) => `<option value="${escapeHtml(f.valor)}">${escapeHtml(f.etiqueta)}${f.archivo ? ` (${escapeHtml(f.archivo)})` : ""}</option>`)
          .join("");
      } else {
        selDia.innerHTML = `<option value="">Sin archivos Bass cargados</option>`;
      }
    }
    if (selBuscar) {
      selBuscar.innerHTML = `<option value="">Todos los días cargados</option>` + fechasInv
        .map((f) => `<option value="${escapeHtml(f.valor)}">${escapeHtml(f.etiqueta)}</option>`)
        .join("");
    }
    if (selAbDia) {
      selAbDia.innerHTML = `<option value="">Solo lista mensual de abiertos</option>` + fechasInv
        .map((f) => `<option value="${escapeHtml(f.valor)}">Incluir sin anotar del ${escapeHtml(f.etiqueta)}</option>`)
        .join("");
    }

    if (fechasInv.length) {
      await cargarPixDia(fechasInv[0].valor);
    }
  } catch (err) {
    if (badge) badge.textContent = "Sin conexión con el servidor local";
    mostrarAviso(err.message, "error");
  }
}

/* Buscador rápido («¿ya llegó?», «¿ya se cobró?») */

async function ejecutarBusqueda(e) {
  if (e) e.preventDefault();
  const montoTxt = document.getElementById("buscar-monto").value.trim();
  const horaTxt = document.getElementById("buscar-hora").value.trim();
  const pagTxt = document.getElementById("buscar-pagador").value.trim();
  const fechaTxt = document.getElementById("buscar-fecha").value.trim();

  const montoVal = normalizarMontoInput(montoTxt);
  if (montoTxt && montoVal === null) {
    mostrarAviso("Escribe un monto válido, por ejemplo 1500, 1.500 o 532,50.", "alerta");
    return;
  }
  if (montoVal === null && !pagTxt && !fechaTxt) {
    mostrarAviso("Escribe al menos un monto, un nombre o elige un día para buscar.", "alerta");
    return;
  }

  const params = new URLSearchParams();
  if (montoVal !== null) params.set("monto", String(montoVal));
  if (horaTxt) params.set("hora", horaTxt);
  if (pagTxt) params.set("pagador", pagTxt);
  if (fechaTxt) params.set("fecha", fechaTxt);

  const btn = document.getElementById("btn-buscar-pix");
  btn.disabled = true;
  btn.textContent = "Buscando…";
  try {
    const res = await pedirDatos(`/api/pix/buscar?${params.toString()}`);
    renderizarResultadoBusqueda(res);
  } catch (err) {
    mostrarAviso(err.message, "error");
  } finally {
    btn.disabled = false;
    btn.textContent = "Buscar pago";
  }
}

function renderizarResultadoBusqueda(res) {
  const cont = document.getElementById("resultado-busqueda");
  const sem = document.getElementById("busqueda-semaforo");
  const tbody = document.getElementById("busqueda-tbody");
  cont.classList.remove("hidden");

  const estilosSem = {
    VERDE_COBRADO: "bg-emerald-950/70 border-emerald-500/50 text-emerald-200",
    AMARILLO_ABIERTO: "bg-amber-950/70 border-amber-500/50 text-amber-200",
    AMARILLO: "bg-amber-950/70 border-amber-500/50 text-amber-200",
    ROJO: "bg-rose-950/70 border-rose-500/50 text-rose-200"
  };
  sem.className = `rounded-xl p-3.5 border text-sm font-semibold ${estilosSem[res.semaforo] || estilosSem.AMARILLO}`;
  sem.textContent = res.estado_resumen;

  if (!res.coincidencias || !res.coincidencias.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-4 text-center text-slate-400">No se encontraron movimientos con esos datos.</td></tr>`;
    return;
  }

  tbody.innerHTML = res.coincidencias.map((c) => {
    const clienteCol = c.etiqueta_actual
      ? `<span class="font-bold text-emerald-300">${escapeHtml(c.etiqueta_actual)}</span>`
      : (c.cliente_propuesto
        ? `<span class="text-amber-300">Propuesto: ${escapeHtml(c.cliente_propuesto)}</span>`
        : `<span class="text-slate-400">Sin asignar</span>`);
    const horaInfo = c.hora
      ? `${escapeHtml(c.hora)}${c.diferencia_min !== null ? ` <span class="text-slate-400">(±${c.diferencia_min} min)</span>` : ""}`
      : "—";
    return `
      <tr class="hover:bg-slate-800/40">
        <td class="py-2 pr-3">
          <div class="font-semibold text-white">${escapeHtml(c.fuente)}</div>
          <div class="text-[10px] text-slate-400">${escapeHtml(c.cuenta)} · fila ${c.fila}</div>
        </td>
        <td class="py-2 pr-3 whitespace-nowrap">
          <div>${escapeHtml(c.fecha || "—")}</div>
          <div class="text-[10px] text-slate-400">${horaInfo}</div>
        </td>
        <td class="py-2 pr-3 font-medium text-slate-200">${escapeHtml(c.pagador)}</td>
        <td class="py-2 pr-3 text-right font-mono font-bold text-emerald-400 whitespace-nowrap">${fmtReales(c.monto)}</td>
        <td class="py-2 pr-3">${badgeEstadoCobro(c.estado_cobro, c.etiqueta_actual)}</td>
        <td class="py-2 pr-3">${clienteCol}</td>
        <td class="py-2 text-slate-400">${escapeHtml(c.motivo || "")}</td>
      </tr>
    `;
  }).join("");

  if (res.truncado) {
    tbody.innerHTML += `<tr><td colspan="7" class="py-2.5 text-center text-amber-300 text-[11px]">Mostrando los primeros ${res.mostradas} de ${res.total_coincidencias} movimientos encontrados. Agrega hora, nombre o día para afinar.</td></tr>`;
  }
}

/* Pestaña 1: Pix del día (Bass) */

async function cargarPixDia(dia) {
  const tbody = document.getElementById("dia-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Leyendo Pix del día ${escapeHtml(dia)} y comparando con grupos…</td></tr>`;
  try {
    const data = await pedirDatos(`/api/pix/dia/${encodeURIComponent(dia)}?incluir_zips=true`);
    aplicarDatosDia(data);
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

async function subirArchivoBass(file) {
  if (!file) return;
  const tbody = document.getElementById("dia-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Leyendo ${escapeHtml(file.name)} y proponiendo clientes…</td></tr>`;
  const fd = new FormData();
  fd.append("archivo", file);
  fd.append("incluir_zips", "true");
  try {
    const data = await pedirDatos("/api/pix/bass/subir", { method: "POST", body: fd });
    aplicarDatosDia(data);
    mostrarAviso(`Archivo ${file.name} leído (${data.resumen.total} Pix).`, "ok");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

function aplicarDatosDia(data) {
  PixState.diaItems = data.items || [];
  PixState.diaActual = data.dia || "";
  PixState.revisionManual = {};

  const r = data.resumen || {};
  document.getElementById("kpi-dia-total").textContent = r.total || 0;
  document.getElementById("kpi-dia-reales").textContent = fmtReales(r.total_reales || 0);
  document.getElementById("kpi-dia-alta").textContent = r.seguridad_alta || 0;
  document.getElementById("kpi-dia-media").textContent = r.seguridad_media || 0;
  document.getElementById("kpi-dia-dudas").textContent = r.dudosos || 0;
  document.getElementById("kpi-dia-abiertos").textContent = r.sin_etiqueta || 0;

  const selCuenta = document.getElementById("filtro-dia-cuenta");
  if (selCuenta) {
    const cuentas = data.cuentas || [];
    selCuenta.innerHTML = `<option value="">Todas las cuentas (${cuentas.length})</option>` +
      cuentas.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");
  }

  renderizarTablaDia();
}

function claveItemDia(it) {
  return `${it.archivo}|${it.pestana}|${it.fila}|${it.bloque}`;
}

function renderizarTablaDia() {
  const tbody = document.getElementById("dia-tbody");
  const q = (document.getElementById("filtro-dia-texto").value || "").trim().toLowerCase();
  const cuenta = document.getElementById("filtro-dia-cuenta").value;
  const filtroEst = document.getElementById("filtro-dia-estado").value;

  const filtrados = PixState.diaItems.filter((it) => {
    if (cuenta && it.pestana !== cuenta) return false;
    if (filtroEst === "dudas" && !it.es_dudoso) return false;
    if (filtroEst === "sin_etiqueta" && it.estado_cobro !== "ABIERTO") return false;
    if (filtroEst === "alta" && it.seguridad !== "ALTA") return false;
    if (q) {
      const texto = `${it.pagador} ${it.cliente_propuesto || ""} ${it.etiqueta_actual || ""} ${it.monto} ${it.pestana}`.toLowerCase();
      if (!texto.includes(q)) return false;
    }
    return true;
  });

  if (!filtrados.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">No hay Pix que coincidan con los filtros elegidos.</td></tr>`;
    return;
  }

  tbody.innerHTML = filtrados.slice(0, 250).map((it) => {
    const k = claveItemDia(it);
    const valRev = PixState.revisionManual[k] !== undefined
      ? PixState.revisionManual[k]
      : (it.etiqueta_actual || it.cliente_propuesto || "");

    const chips = (it.candidatos || []).slice(0, 3).map((c) =>
      `<button type="button" class="btn-chip-cand px-1.5 py-0.5 rounded bg-slate-800 hover:bg-emerald-600/30 border border-slate-700 text-[10px] text-slate-200 transition" data-key="${escapeHtml(k)}" data-cli="${escapeHtml(c.cliente)}">${escapeHtml(c.cliente)}</button>`
    ).join(" ");

    const filaCls = it.es_dudoso ? "bg-rose-950/15 hover:bg-rose-950/25" : "hover:bg-slate-800/40";
    return `
      <tr class="${filaCls}">
        <td class="py-2 pr-3 whitespace-nowrap">
          <div class="font-semibold text-white">${escapeHtml(it.pestana)}</div>
          <div class="text-[10px] text-slate-400">${escapeHtml(it.hora || it.fecha || "—")} · fila ${it.fila}</div>
        </td>
        <td class="py-2 pr-3 font-medium text-slate-200">${escapeHtml(it.pagador)}</td>
        <td class="py-2 pr-3 text-right font-mono font-bold text-emerald-400 whitespace-nowrap">${fmtReales(it.monto)}</td>
        <td class="py-2 pr-3">
          <div class="font-bold ${it.cliente_propuesto ? "text-white" : "text-slate-400"}">${escapeHtml(it.cliente_propuesto || "Sin propuesta")}</div>
          ${chips ? `<div class="flex flex-wrap gap-1 mt-1">${chips}</div>` : ""}
        </td>
        <td class="py-2 pr-3 max-w-xs">
          <div class="mb-1">${badgeSeguridad(it.seguridad)}</div>
          <div class="text-[11px] text-slate-400 leading-snug">${escapeHtml(it.motivo || "")}</div>
        </td>
        <td class="py-2 pr-3">${badgeEstadoCobro(it.estado_cobro, it.etiqueta_actual)}</td>
        <td class="py-2">
          <input type="text" class="input-rev-cliente w-32 bg-slate-950 border border-slate-700 focus:border-emerald-500 rounded-lg px-2 py-1 text-xs text-white focus:outline-none" data-key="${escapeHtml(k)}" value="${escapeHtml(valRev)}" placeholder="Escribir cliente…">
        </td>
      </tr>
    `;
  }).join("");

  if (filtrados.length > 250) {
    tbody.innerHTML += `<tr><td colspan="7" class="py-3 text-center text-slate-400 text-[11px]">Mostrando los primeros 250 de ${filtrados.length} Pix. Usa los filtros para acotar la vista.</td></tr>`;
  }

  tbody.querySelectorAll(".input-rev-cliente").forEach((inp) => {
    inp.addEventListener("input", () => {
      PixState.revisionManual[inp.dataset.key] = inp.value;
    });
  });

  tbody.querySelectorAll(".btn-chip-cand").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.key;
      const cli = btn.dataset.cli;
      PixState.revisionManual[k] = cli;
      const inp = tbody.querySelector(`.input-rev-cliente[data-key="${CSS.escape(k)}"]`);
      if (inp) inp.value = cli;
    });
  });
}

async function copiarListaDiaRevisada() {
  if (!PixState.diaItems.length) {
    mostrarAviso("Primero carga un día para copiar la lista.", "alerta");
    return;
  }
  const encabezados = ["Cuenta", "Fecha", "Hora", "Quien pago", "Monto (R$)", "Cliente revisado", "Seguridad"];
  const lineas = [encabezados.join("\t")];
  PixState.diaItems.forEach((it) => {
    const k = claveItemDia(it);
    const cli = PixState.revisionManual[k] !== undefined
      ? PixState.revisionManual[k]
      : (it.etiqueta_actual || it.cliente_propuesto || "");
    lineas.push([
      it.pestana,
      it.fecha || "",
      it.hora || "",
      it.pagador,
      String(it.monto).replace(".", ","),
      cli,
      it.seguridad
    ].join("\t"));
  });
  try {
    await navigator.clipboard.writeText(lineas.join("\n"));
    mostrarAviso("Lista copiada. Ya puedes pegarla en tu hoja de cálculo.", "ok");
  } catch (_) {
    mostrarAviso("No se pudo copiar automáticamente; revisa los permisos del navegador.", "alerta");
  }
}

/* Pestaña 2: Abiertos */

async function cargarAbiertos() {
  const tbody = document.getElementById("abiertos-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Cruzando abiertos con los Bass y el historial de clientes…</td></tr>`;
  const diaSel = document.getElementById("abiertos-dia-select").value;
  const qs = diaSel ? `?dia=${encodeURIComponent(diaSel)}` : "";
  try {
    const data = await pedirDatos(`/api/pix/abiertos${qs}`);
    PixState.abiertosData = data;
    PixState.mostrarTodosAbiertos = false;
    const r = data.resumen || {};
    document.getElementById("kpi-ab-pendientes").textContent = r.pix_pendientes || 0;
    document.getElementById("kpi-ab-sugeridos").textContent = r.pix_con_sugerencia || 0;
    document.getElementById("kpi-ab-cobrados").textContent = r.pix_ya_con_cliente || 0;
    document.getElementById("kpi-ab-bb").textContent = r.bb_total || 0;
    renderizarTablaAbiertos();
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

function renderizarTablaAbiertos() {
  const tbody = document.getElementById("abiertos-tbody");
  const contLabel = document.getElementById("abiertos-conteo-visible");
  const data = PixState.abiertosData;
  if (!data) return;

  const vista = document.getElementById("filtro-ab-vista").value;
  const q = (document.getElementById("filtro-ab-texto").value || "").trim().toLowerCase();

  let lista = [];
  if (vista === "pix_sugeridos") {
    lista = (data.abiertos_pix || []).filter((x) => x.estado === "PENDIENTE" && x.cliente_sugerido);
  } else if (vista === "pix_pendientes") {
    lista = (data.abiertos_pix || []).filter((x) => x.estado === "PENDIENTE");
  } else if (vista === "pix_todos") {
    lista = data.abiertos_pix || [];
  } else if (vista === "bb") {
    lista = data.abiertos_bb || [];
  } else if (vista === "del_dia") {
    lista = data.abiertos_del_dia || [];
  }

  if (q) {
    lista = lista.filter((x) => {
      const txt = `${x.cuenta} ${x.pagador || x.descripcion || ""} ${x.cliente_sugerido || ""} ${x.etiqueta_resuelta || ""} ${x.monto}`.toLowerCase();
      return txt.includes(q);
    });
  }

  if (!lista.length) {
    contLabel.textContent = "0 registros mostrados";
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">No hay registros abiertos para esta vista.</td></tr>`;
    return;
  }

  const limite = PixState.mostrarTodosAbiertos ? lista.length : 250;
  const visibles = lista.slice(0, limite);
  contLabel.textContent = visibles.length < lista.length
    ? `Mostrando ${visibles.length} de ${lista.length} registros`
    : `${lista.length} registro(s) mostrados`;

  const badgeSit = (x) => {
    if (x.estado === "YA_CON_CLIENTE") {
      const dias = x.dias_hasta_etiqueta !== null && x.dias_hasta_etiqueta !== undefined ? ` (+${x.dias_hasta_etiqueta}d)` : "";
      return `<span class="inline-flex px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-700/60 text-[10px] font-semibold">Ya anotado: ${escapeHtml(x.etiqueta_resuelta)}${dias}</span>`;
    }
    if (x.estado === "EN_VERIF") {
      return `<span class="inline-flex px-2 py-0.5 rounded-md bg-purple-950 text-purple-300 border border-purple-700/60 text-[10px] font-semibold">En revisión (${escapeHtml(x.etiqueta_resuelta)})</span>`;
    }
    if (x.estado === "INTERNO") {
      return `<span class="inline-flex px-2 py-0.5 rounded-md bg-slate-800 text-slate-300 border border-slate-700 text-[10px] font-semibold">Interno</span>`;
    }
    return `<span class="inline-flex px-2 py-0.5 rounded-md bg-amber-950 text-amber-300 border border-amber-700/60 text-[10px] font-semibold">Pendiente</span>`;
  };

  tbody.innerHTML = visibles.map((x) => `
    <tr class="hover:bg-slate-800/40">
      <td class="py-2 pr-3 font-semibold text-white whitespace-nowrap">${escapeHtml(x.cuenta)}</td>
      <td class="py-2 pr-3 whitespace-nowrap text-slate-300">${escapeHtml(x.fecha || "—")} ${escapeHtml(x.hora || "")}</td>
      <td class="py-2 pr-3 text-slate-200">${escapeHtml(x.pagador || x.descripcion || "—")}</td>
      <td class="py-2 pr-3 text-right font-mono font-bold text-emerald-400 whitespace-nowrap">${fmtReales(x.monto)}</td>
      <td class="py-2 pr-3">${badgeSit(x)}</td>
      <td class="py-2 pr-3">
        ${x.cliente_sugerido
          ? `<div class="font-bold text-emerald-300">${escapeHtml(x.cliente_sugerido)}</div><div class="mt-0.5">${badgeSeguridad(x.seguridad)}</div>`
          : `<span class="text-slate-500">—</span>`}
      </td>
      <td class="py-2 text-slate-400 max-w-xs">${escapeHtml(x.motivo_sugerencia || "")}</td>
    </tr>
  `).join("");

  if (visibles.length < lista.length) {
    tbody.innerHTML += `
      <tr>
        <td colspan="7" class="py-3 text-center text-slate-300 text-xs">
          Mostrando ${visibles.length} de ${lista.length} registros.
          <button type="button" id="btn-ab-ver-todos" class="ml-2 px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-emerald-300 font-semibold">
            Mostrar todos (${lista.length})
          </button>
        </td>
      </tr>
    `;
    const btnVer = document.getElementById("btn-ab-ver-todos");
    if (btnVer) {
      btnVer.addEventListener("click", () => {
        PixState.mostrarTodosAbiertos = true;
        renderizarTablaAbiertos();
      });
    }
  }
}

/* Pestaña 3: Extracto Banco do Brasil */

async function cargarExtractoBBMes() {
  const tbody = document.getElementById("bb-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Leyendo extracto del Banco do Brasil…</td></tr>`;
  try {
    const data = await pedirDatos("/api/pix/bb");
    PixState.bbData = data;
    PixState.mostrarTodosBB = false;
    renderizarTablaBB();
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

async function cargarUltimoEnvioNavegadorBB() {
  const tbody = document.getElementById("bb-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Buscando último envío del navegador…</td></tr>`;
  try {
    const res = await pedirDatos("/api/pix/bb/extension/ultimos");
    if (!res.tiene_envios || !res.ultimo) {
      PixState.bbData = { items: [], resumen: { total: 0, total_reales: 0, con_propuesta: 0 } };
      renderizarTablaBB();
      mostrarAviso("Todavía no llegaron depósitos desde el botón del navegador.", "info");
      return;
    }
    PixState.bbData = res.ultimo;
    PixState.mostrarTodosBB = false;
    renderizarTablaBB();
    mostrarAviso(`Último envío del navegador cargado (${res.ultimo.resumen.total} depósitos).`, "ok");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

async function procesarTablaPegadaBB() {
  const texto = document.getElementById("bb-texto-pegar").value.trim();
  if (!texto) {
    mostrarAviso("Pega primero las líneas del extracto del Banco do Brasil.", "alerta");
    return;
  }
  const tbody = document.getElementById("bb-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Analizando depósitos pegados…</td></tr>`;
  try {
    const data = await pedirDatos("/api/pix/bb/pegar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto })
    });
    PixState.bbData = data;
    PixState.mostrarTodosBB = false;
    renderizarTablaBB();
    mostrarAviso(`Se leyeron ${data.resumen.total} depósito(s) válidos.`, "ok");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

function renderizarTablaBB() {
  const tbody = document.getElementById("bb-tbody");
  const info = document.getElementById("bb-info-resumen");
  const contLabel = document.getElementById("bb-conteo-visible");
  const data = PixState.bbData;
  if (!data) return;

  const q = (document.getElementById("filtro-bb-texto").value || "").trim().toLowerCase();
  let items = data.items || [];
  const r = data.resumen || {};
  if (info) {
    const ign = data.lineas_ignoradas ? ` · ${data.lineas_ignoradas} líneas ignoradas (salidas o encabezados)` : "";
    const rec = data.recibido_en ? ` · Recibido ${data.recibido_en}` : "";
    const cta = data.cuenta ? `${data.cuenta} · ` : "";
    info.textContent = `${cta}${r.total || 0} depósitos (${fmtReales(r.total_reales || 0)}) · ${r.con_propuesta || 0} con cliente propuesto${ign}${rec}`;
  }

  if (q) {
    items = items.filter((it) => {
      const txt = `${it.fecha || ""} ${it.descripcion || ""} ${it.doc_id || ""} ${it.monto} ${it.cliente_propuesto || ""} ${it.etiqueta_actual || ""} ${it.etiqueta_existente_bb || ""}`.toLowerCase();
      return txt.includes(q);
    });
  }

  if (!items.length) {
    if (contLabel) contLabel.textContent = "0 depósitos mostrados";
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">No se encontraron depósitos positivos para mostrar.</td></tr>`;
    return;
  }

  const limite = PixState.mostrarTodosBB ? items.length : 200;
  const visibles = items.slice(0, limite);
  if (contLabel) {
    contLabel.textContent = visibles.length < items.length
      ? `Mostrando ${visibles.length} de ${items.length} depósitos`
      : `${items.length} depósito(s) mostrados`;
  }

  tbody.innerHTML = visibles.map((it) => {
    const excluido = it.cuenta_en_total === false;
    const montoCls = excluido ? "line-through text-slate-500" : "text-emerald-400";
    const confBadge = (it.estado_conferencia && it.estado_conferencia !== "OK")
      ? `<div class="mt-1">${badgeConferencia(it.estado_conferencia)}</div>`
      : "";
    return `
    <tr class="${excluido ? "bg-rose-950/15 hover:bg-rose-950/25" : "hover:bg-slate-800/40"}">
      <td class="py-2 pr-3 whitespace-nowrap text-slate-300">${escapeHtml(it.fecha || "—")} ${escapeHtml(it.hora || "")}</td>
      <td class="py-2 pr-3 text-slate-200">${escapeHtml(it.descripcion || "—")}</td>
      <td class="py-2 pr-3 font-mono text-[11px] text-slate-400">${escapeHtml(it.doc_id || "—")}</td>
      <td class="py-2 pr-3 text-right font-mono font-bold ${montoCls} whitespace-nowrap">${fmtReales(it.monto)}</td>
      <td class="py-2 pr-3">
        ${it.cliente_propuesto
          ? `<div class="font-bold text-white">${escapeHtml(it.cliente_propuesto)}</div><div class="mt-0.5">${badgeSeguridad(it.seguridad)}</div>`
          : badgeSeguridad("SIN_PROPUESTA")}
      </td>
      <td class="py-2 pr-3">${badgeEstadoCobro(it.estado_cobro, it.etiqueta_actual || it.etiqueta_existente_bb)}${confBadge}</td>
      <td class="py-2 text-slate-400 max-w-xs">
        ${it.duplicado_en_bb ? `<span class="text-amber-300 font-semibold">Ya figura en BB · </span>` : ""}
        ${escapeHtml(it.motivo || "")}
      </td>
    </tr>
  `;
  }).join("");

  if (visibles.length < items.length) {
    tbody.innerHTML += `
      <tr>
        <td colspan="7" class="py-3 text-center text-slate-300 text-xs">
          Mostrando ${visibles.length} de ${items.length} depósitos.
          <button type="button" id="btn-bb-ver-todos" class="ml-2 px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-emerald-300 font-semibold">
            Mostrar todos (${items.length})
          </button>
        </td>
      </tr>
    `;
    const btnVer = document.getElementById("btn-bb-ver-todos");
    if (btnVer) {
      btnVer.addEventListener("click", () => {
        PixState.mostrarTodosBB = true;
        renderizarTablaBB();
      });
    }
  }
}

/* Pestaña 4: Otro banco (Lector CSV genérico) */

async function leerCsvArchivo() {
  const input = document.getElementById("csv-archivo");
  const banco = document.getElementById("csv-nombre-banco").value.trim() || "Otro banco";
  if (!input.files || !input.files.length) {
    mostrarAviso("Elige primero un archivo CSV de tu computadora.", "alerta");
    return;
  }
  const fd = new FormData();
  fd.append("archivo", input.files[0]);
  fd.append("nombre_banco", banco);
  fd.append("proponer_clientes", "true");
  try {
    const data = await pedirDatos("/api/pix/csv/leer", { method: "POST", body: fd });
    renderizarResultadoCSV(data);
  } catch (err) {
    mostrarAviso(err.message, "error");
  }
}

async function leerCsvTexto() {
  const contenido = document.getElementById("csv-texto-pegar").value.trim();
  const banco = document.getElementById("csv-nombre-banco").value.trim() || "Otro banco";
  if (!contenido) {
    mostrarAviso("Pega primero las líneas del archivo CSV.", "alerta");
    return;
  }
  try {
    const data = await pedirDatos("/api/pix/csv/texto", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ contenido, nombre_banco: banco, proponer_clientes: true })
    });
    renderizarResultadoCSV(data);
  } catch (err) {
    mostrarAviso(err.message, "error");
  }
}

function renderizarResultadoCSV(data) {
  const diag = document.getElementById("csv-diagnostico");
  const tbody = document.getElementById("csv-tbody");
  diag.classList.remove("hidden");

  if (!data.detectado) {
    diag.className = "rounded-xl p-3.5 border text-xs space-y-1.5 bg-rose-950/60 border-rose-500/50 text-rose-200";
    const enc = (data.encabezados_encontrados || []).map(escapeHtml).join(" · ") || "ninguno reconocido";
    diag.innerHTML = `
      <div class="font-bold">No se pudo leer automáticamente este formato</div>
      <div>${escapeHtml(data.error || "Faltan columnas obligatorias.")}</div>
      <div class="text-rose-300/90">Títulos encontrados: ${enc}</div>
    `;
    tbody.innerHTML = `<tr><td colspan="5" class="py-5 text-center text-slate-400">Corrige el archivo o revisa sus encabezados (Fecha, Hora, Nombre, Valor).</td></tr>`;
    return;
  }

  const mp = data.mapeo_detectado || {};
  const avisos = (data.advertencias || []).map((a) => `<li class="text-amber-300">• ${escapeHtml(a)}</li>`).join("");
  diag.className = "rounded-xl p-3.5 border text-xs space-y-1.5 bg-emerald-950/50 border-emerald-500/40 text-emerald-200";
  diag.innerHTML = `
    <div class="font-bold">Columnas detectadas automáticamente (${data.entradas_validas} ingresos válidos, ${data.salidas_o_ignoradas} salidas/filas omitidas)</div>
    <div class="text-slate-200">
      Fecha: <strong>${escapeHtml(mp.fecha || "—")}</strong> ·
      Hora: <strong>${escapeHtml(mp.hora || "dentro de fecha / sin hora")}</strong> ·
      Monto: <strong>${escapeHtml(mp.monto || "—")}</strong> ·
      Nombre: <strong>${escapeHtml(mp.nombre || mp.descripcion || "sin columna de nombre")}</strong>
    </div>
    ${avisos ? `<ul class="pt-1 space-y-0.5">${avisos}</ul>` : ""}
  `;

  const movs = data.movimientos || [];
  if (!movs.length) {
    tbody.innerHTML = `<tr><td colspan="5" class="py-5 text-center text-slate-400">No se encontraron ingresos positivos en el archivo.</td></tr>`;
    return;
  }

  tbody.innerHTML = movs.map((m) => `
    <tr class="hover:bg-slate-800/40">
      <td class="py-2 pr-3 whitespace-nowrap text-slate-300">${escapeHtml(m.fecha || "—")} ${escapeHtml(m.hora || "")}</td>
      <td class="py-2 pr-3 text-slate-200">${escapeHtml(m.pagador || m.descripcion || "—")}</td>
      <td class="py-2 pr-3 text-right font-mono font-bold text-emerald-400 whitespace-nowrap">${fmtReales(m.monto)}</td>
      <td class="py-2 pr-3 font-bold ${m.cliente_propuesto ? "text-white" : "text-slate-400"}">${escapeHtml(m.cliente_propuesto || "Sin propuesta")}</td>
      <td class="py-2">
        <div class="mb-0.5">${badgeSeguridad(m.seguridad)}</div>
        <div class="text-[11px] text-slate-400">${escapeHtml(m.motivo || "")}</div>
      </td>
    </tr>
  `).join("");
}

/* Pestaña 5: Lista de Conferencia (marcas x y 2) */

async function leerListaConferencia() {
  const texto = document.getElementById("conf-texto-pegar").value.trim();
  if (!texto) {
    mostrarAviso("Pega primero las líneas de la lista de Conferencia.", "alerta");
    return;
  }
  const tbody = document.getElementById("conf-tbody");
  tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">Revisando marcas y calculando total válido…</td></tr>`;
  try {
    const data = await pedirDatos("/api/pix/conferencia/leer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto, proponer_clientes: true })
    });
    renderizarListaConferencia(data);
    mostrarAviso(`Lista revisada: ${data.resumen.validos} válidos, ${data.resumen.no_entro} no entró, ${data.resumen.duplicados} duplicados, ${data.resumen.por_confirmar} por confirmar.`, "ok");
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-rose-400">${escapeHtml(err.message)}</td></tr>`;
    mostrarAviso(err.message, "error");
  }
}

function renderizarListaConferencia(data) {
  const r = data.resumen || {};
  document.getElementById("kpi-conf-total-rs").textContent = fmtReales(r.total_reales || 0);
  document.getElementById("kpi-conf-validos").textContent = r.validos || 0;
  document.getElementById("kpi-conf-no-entro").textContent = r.no_entro || 0;
  document.getElementById("kpi-conf-duplicados").textContent = r.duplicados || 0;
  document.getElementById("kpi-conf-por-confirmar").textContent = r.por_confirmar || 0;

  const info = document.getElementById("conf-info-resumen");
  if (info) {
    info.textContent = `Total válido: ${fmtReales(r.total_reales || 0)} · Excluido por marcas/dudas: ${fmtReales(r.total_excluidos_reales || 0)}`;
  }

  const tbody = document.getElementById("conf-tbody");
  const items = data.items || [];
  if (!items.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">No se encontraron líneas con monto o marca en el texto pegado.</td></tr>`;
    return;
  }

  tbody.innerHTML = items.map((it) => {
    const suma = it.cuenta_en_total === true;
    const filaCls = suma ? "hover:bg-slate-800/40" : "bg-rose-950/15 hover:bg-rose-950/25";
    const montoTxt = it.monto !== null && it.monto !== undefined ? fmtReales(it.monto) : "—";
    const montoCls = suma ? "text-emerald-400" : "line-through text-slate-500";
    return `
      <tr class="${filaCls}">
        <td class="py-2 pr-3 font-mono text-[11px] text-slate-200">${escapeHtml(it.linea_original)}</td>
        <td class="py-2 pr-3 text-slate-300">${escapeHtml(it.pagador || "—")}</td>
        <td class="py-2 pr-3 text-right font-mono font-bold ${montoCls} whitespace-nowrap">${montoTxt}</td>
        <td class="py-2 pr-3">${badgeConferencia(it.estado_conferencia)}</td>
        <td class="py-2 pr-3 font-semibold ${suma ? "text-emerald-400" : "text-rose-400"}">${suma ? "Sí" : "No"}</td>
        <td class="py-2 pr-3 font-bold ${it.cliente_propuesto ? "text-white" : "text-slate-400"}">${escapeHtml(it.cliente_propuesto || "—")}</td>
        <td class="py-2 text-slate-400 max-w-xs">${escapeHtml(it.motivo || "")}</td>
      </tr>
    `;
  }).join("");
}

/* Arranque */

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  cargarResumenInicial();

  document.getElementById("form-buscar-pix").addEventListener("submit", ejecutarBusqueda);
  document.getElementById("btn-limpiar-busqueda").addEventListener("click", () => {
    document.getElementById("buscar-monto").value = "";
    document.getElementById("buscar-hora").value = "";
    document.getElementById("buscar-pagador").value = "";
    document.getElementById("buscar-fecha").value = "";
    document.getElementById("resultado-busqueda").classList.add("hidden");
  });

  document.getElementById("btn-cargar-dia").addEventListener("click", () => {
    const dia = document.getElementById("dia-select").value;
    if (dia) cargarPixDia(dia);
  });
  document.getElementById("input-subir-bass").addEventListener("change", (e) => {
    const f = e.target.files && e.target.files[0];
    if (f) subirArchivoBass(f);
    e.target.value = "";
  });
  document.getElementById("btn-copiar-dia").addEventListener("click", copiarListaDiaRevisada);
  document.getElementById("filtro-dia-texto").addEventListener("input", renderizarTablaDia);
  document.getElementById("filtro-dia-cuenta").addEventListener("change", renderizarTablaDia);
  document.getElementById("filtro-dia-estado").addEventListener("change", renderizarTablaDia);

  document.getElementById("btn-cargar-abiertos").addEventListener("click", cargarAbiertos);
  document.getElementById("filtro-ab-texto").addEventListener("input", () => {
    PixState.mostrarTodosAbiertos = false;
    renderizarTablaAbiertos();
  });
  document.getElementById("filtro-ab-vista").addEventListener("change", () => {
    PixState.mostrarTodosAbiertos = false;
    renderizarTablaAbiertos();
  });

  document.getElementById("btn-cargar-bb-mes").addEventListener("click", cargarExtractoBBMes);
  document.getElementById("btn-cargar-bb-extension").addEventListener("click", cargarUltimoEnvioNavegadorBB);
  document.getElementById("btn-procesar-bb-pegar").addEventListener("click", procesarTablaPegadaBB);
  document.getElementById("filtro-bb-texto").addEventListener("input", () => {
    PixState.mostrarTodosBB = false;
    renderizarTablaBB();
  });

  document.getElementById("btn-leer-csv-archivo").addEventListener("click", leerCsvArchivo);
  document.getElementById("btn-leer-csv-texto").addEventListener("click", leerCsvTexto);
  document.getElementById("btn-leer-conferencia").addEventListener("click", leerListaConferencia);
});

const LOGIN_URL =
  "/apps/accesos-menues/frontend/index.html?return_to=%2Fportal-corporativo%2F";
const ACCESS_ADMIN_URL = "/apps/accesos-menues/frontend/index.html";

const FUNCTIONAL_MODULES = [
  {
    code: "COMERCIALIA",
    title: "Inteligencia Comercial",
    description: "Analiza ventas, márgenes, presupuestos y clientes con escenarios e IA analítica.",
    image: "assets/modules/ventas.svg",
  },
  {
    code: "COTIZADOR",
    title: "Cotizador con IA",
    description: "Estima costos, márgenes y escenarios de cotización industrial con soporte analítico.",
    image: "assets/modules/cotizador.svg",
  },
  {
    code: "TUTORIALS",
    title: "SysproElearning",
    description: "Base de conocimiento, guías, manuales y búsqueda inteligente de SYSPRO.",
    image: "assets/modules/documentos.svg",
  },
  {
    code: "RESPALDOS_SYSPRO",
    title: "Respaldos y Restauraciones",
    description: "Supervisa respaldos, restauraciones, agentes y bitácoras de SYSPRO.",
    image: "assets/modules/respaldos.svg",
  },
  {
    code: "RRHH_ASISTENTE_IA",
    title: "Asistente RRHH -IA",
    description: "Consulta y analiza información de RRHH mediante el asistente inteligente.",
    image: "assets/modules/rrhh.svg",
  },
  {
    code: "COMPRAS",
    title: "Compras",
    description: "Proveedores, ordenes, aprobaciones y recepciones.",
    image: "assets/modules/compras.svg",
  },
  {
    code: "RRHH_SIMULACION",
    title: "RRHH",
    description: "Empleados, nomina, marcacion y planificacion de personal.",
    image: "assets/modules/rrhh.svg",
  },
  {
    code: "BG_PYG",
    title: "Finanzas",
    description: "Balance, resultados, costos y desempeno financiero.",
    image: "assets/modules/finanzas.svg",
  },
  {
    code: "SYSPROMOM",
    title: "Manufactura",
    description: "SysproMOM · Management of Manufacturing.",
    image: "assets/modules/produccion.svg",
  },
  {
    code: "MARCACION_7TIME",
    title: "Marcación 7 Time",
    description: "Control de asistencia, marcaciones, horarios y comparación de jornadas del personal.",
    image: "assets/modules/marcacion.svg",
  },
  {
    code: "DOCUMENTOS_ELECTRONICOS",
    title: "Documentos Electrónicos",
    description: "Monitorea comprobantes y documentos electrónicos, estados de envío y autorización.",
    image: "assets/modules/documentos.svg",
  },
  {
    code: "SIMULADOR_COSTOS",
    title: "Simulador de Costos",
    description: "Analiza Cost Driver REAL, tasas, WIP y escenarios de costo industrial para apoyar decisiones.",
    image: "assets/modules/costos.svg",
  },
];

const modulesGrid = document.getElementById("portalModules");
const nav = document.getElementById("portalNav");
const adminButton = document.getElementById("adminAccessButton");
const logoutButton = document.getElementById("logoutButton");
const externalAccessBoard = document.getElementById("externalAccessBoard");
const externalAccessGrid = document.getElementById("portalExternalAccesses");
const externalCommandDialog = document.getElementById("externalCommandDialog");
const externalCommandText = document.getElementById("externalCommandText");

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[char]);
}

function setText(id, value) {
  const node = document.getElementById(id);
  if (node) node.textContent = String(value ?? "");
}

function readCookie(name) {
  const prefix = `${name}=`;
  const item = document.cookie
    .split("; ")
    .find((row) => row.startsWith(prefix));
  return item ? decodeURIComponent(item.slice(prefix.length)) : "";
}

async function fetchJson(url, options = {}) {
  const requestOptions = { ...options, credentials: "same-origin" };
  const headers = new Headers(requestOptions.headers || {});
  const method = String(requestOptions.method || "GET").toUpperCase();
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const csrf = readCookie("plataforma_csrf");
    if (csrf) headers.set("X-CSRF-Token", csrf);
  }
  requestOptions.headers = headers;
  const response = await fetch(url, requestOptions);
  if (!response.ok) {
    let message = `HTTP ${response.status}`;
    try {
      const payload = await response.json();
      message = payload?.error?.message || payload?.detail || message;
    } catch (error) {
      void error;
    }
    const requestError = new Error(message);
    requestError.status = response.status;
    throw requestError;
  }
  return response.json();
}

async function openPortal(portal) {
  try {
    const decision = await fetchJson("/api/portal/autorizar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        portal_codigo: portal.codigo,
        accion: "abrir",
      }),
    });
    if (!decision.allow || !decision.destination) {
      setText("portalWelcome", `Acceso denegado: ${decision.reason || "sin autorizacion"}`);
      return;
    }
    const target = new URL(
      decision.launch_url || decision.destination,
      window.location.href,
    ).toString();
    // El subportal toma el control en la misma pestaña. Al salir, el
    // mecanismo estándar del módulo devuelve al Portal Corporativo.
    window.location.assign(target);
  } catch (error) {
    setText("portalWelcome", `No se pudo abrir el modulo: ${error.message}`);
  }
}

function renderAuthorizedModules(context) {
  const authorized = new Map(
    (context.portales || []).map((portal) => [portal.codigo, portal]),
  );
  const modules = FUNCTIONAL_MODULES
    .map((module) => ({
      ...module,
      portal: authorized.get(module.code),
    }))
    .filter((module) => module.portal);

  setText("moduleCount", `${modules.length} modulo${modules.length === 1 ? "" : "s"}`);
  if (!modules.length) {
    modulesGrid.innerHTML = `
      <div class="module-empty">No tienes dashboards funcionales autorizados.</div>
    `;
  } else {
    modulesGrid.innerHTML = modules.map((module) => `
      <a class="module-dashboard-card" href="/portal/abrir/${encodeURIComponent(module.code)}" data-portal-code="${escapeHtml(module.code)}">
        <img class="module-card-image" src="${escapeHtml(module.image)}" alt="${escapeHtml(module.title)}">
        <div class="module-card-copy">
          <strong>${escapeHtml(module.title)}</strong>
          <span>${escapeHtml(module.description)}</span>
          <div class="module-card-meta"><span>Ir al portal</span><span>→</span></div>
        </div>
      </a>
    `).join("");
  }

  nav.innerHTML = [
    '<a class="active" href="/portal-corporativo/">Inicio</a>',
    ...modules.map(
      (module) =>
        `<a href="/portal/abrir/${encodeURIComponent(module.code)}" data-portal-code="${escapeHtml(module.code)}" title="${escapeHtml(module.title)}">${escapeHtml(module.title)}</a>`,
    ),
  ].join("");

  if (authorized.has("ACCESOS") && adminButton) {
    adminButton.hidden = false;
    adminButton.addEventListener("click", () => {
      window.location.assign("/portal/abrir/ACCESOS");
    });
  }
}

function externalAppInitials(name) {
  const words = String(name || "").trim().split(/\s+/).filter(Boolean);
  if (!words.length) return "EX";
  return words.slice(0, 2).map((word) => word[0]).join("").toUpperCase();
}

async function openExternalAccess(access) {
  try {
    const result = await fetchJson(
      `/api/portal/accesos-externos/${encodeURIComponent(access.sistema)}/lanzar`,
      { method: "POST" },
    );
    if (result.modo === "url" && result.url_acceso) {
      window.open(result.url_acceso, "_blank", "noopener");
      setText("portalWelcome", `Abriendo ${access.nombre}...`);
      return;
    }
    if (result.modo === "protocolo" && result.protocolo_url) {
      setText("portalWelcome", `Solicitando apertura de ${access.nombre}...`);
      const launcher = document.createElement("a");
      launcher.href = result.protocolo_url;
      launcher.rel = "noopener";
      document.body.appendChild(launcher);
      launcher.click();
      launcher.remove();
      return;
    }
    throw new Error("La aplicacion no devolvio una forma de apertura.");
  } catch (error) {
    setText("portalWelcome", `No se pudo abrir ${access.nombre}: ${error.message}`);
  }
}

async function showExternalCommand(access) {
  try {
    const result = await fetchJson(
      `/api/portal/accesos-externos/${encodeURIComponent(access.sistema)}/comando`,
      { method: "POST" },
    );
    if (!externalCommandDialog || !externalCommandText) return;
    externalCommandText.textContent = result.comando || result.url_acceso || "";
    if (typeof externalCommandDialog.showModal === "function") {
      externalCommandDialog.showModal();
    }
  } catch (error) {
    setText("portalWelcome", `No se pudo preparar el comando: ${error.message}`);
  }
}

function renderExternalAccesses(context) {
  if (!externalAccessBoard || !externalAccessGrid) return;
  const accesses = (context.accesos_externos || []).filter(
    (access) => access.configurado && access.estado === "ACTIVO",
  );
  externalAccessBoard.hidden = accesses.length === 0;
  setText(
    "externalAccessCount",
    `${accesses.length} acceso${accesses.length === 1 ? "" : "s"}`,
  );
  if (!accesses.length) {
    externalAccessGrid.innerHTML = "";
    return;
  }
  externalAccessGrid.innerHTML = accesses
    .map(
      (access) => `
        <article class="external-app-card">
          <div class="external-app-mark">${escapeHtml(externalAppInitials(access.nombre))}</div>
          <div class="external-app-copy">
            <strong>${escapeHtml(access.nombre)}</strong>
            <span>${escapeHtml(access.usuario_externo || "Sin usuario")} · ${
              access.sistema === "SYSPRO"
                ? "Cliente Windows"
                : escapeHtml(access.url_acceso || "")
            }</span>
          </div>
          <div class="external-app-actions">
            <button class="external-app-open" type="button" data-external-open="${escapeHtml(access.sistema)}">Abrir</button>
            ${
              access.sistema === "SYSPRO"
                ? `<button class="external-app-command" type="button" data-external-command="${escapeHtml(access.sistema)}">Ver comando</button>`
                : ""
            }
          </div>
        </article>
      `,
    )
    .join("");
  externalAccessGrid.querySelectorAll("[data-external-open]").forEach((button) => {
    const access = accesses.find((item) => item.sistema === button.dataset.externalOpen);
    if (access) button.addEventListener("click", () => openExternalAccess(access));
  });
  externalAccessGrid.querySelectorAll("[data-external-command]").forEach((button) => {
    const access = accesses.find((item) => item.sistema === button.dataset.externalCommand);
    if (access) button.addEventListener("click", () => showExternalCommand(access));
  });
}

async function loadPortal() {
  try {
    const session = await fetchJson("/api/auth/session");
    if (session.must_change_password) {
      window.location.assign(
        "/apps/accesos-menues/frontend/index.html?return_to=%2Fportal-corporativo%2F&change_password=1",
      );
      return;
    }
    const context = await fetchJson("/api/portal/contexto");
    const user = context.usuario || {};
    const roles = Array.isArray(context.roles) ? context.roles : [];
    setText("portalWelcome", "Sesión verificada");
    setText("portalUserName", user.nombre || "Usuario");
    setText("portalUserRole", user.cargo || roles[0]?.nombre || "Usuario");
    setText("portalHeroTitle", `Bienvenido, ${user.nombre || "usuario"}`);
    setText("portalHeroSubtitle", `${user.correo || ""} · contexto verificado`);
    setText("portalVersion", `v${context.version || "0.3.0"} · Online`);
    setText("securityModeLabel", `Modo ${context.modo_seguridad || "local"}`);
    renderAuthorizedModules(context);
    renderExternalAccesses(context);
  } catch (error) {
    if (error.status === 401) {
      window.location.assign(LOGIN_URL);
      return;
    }
    setText("portalWelcome", `No se pudo cargar el portal: ${error.message}`);
    modulesGrid.innerHTML = `
      <div class="module-empty">No fue posible cargar los dashboards autorizados.</div>
    `;
  }
}

if (logoutButton) {
  logoutButton.addEventListener("click", async () => {
    try {
      await fetchJson("/api/auth/logout", { method: "POST" });
    } finally {
      window.location.assign(LOGIN_URL);
    }
  });
}

document.getElementById("closeExternalCommandBtn")?.addEventListener("click", () => {
  externalCommandDialog?.close();
});
document.getElementById("closeExternalCommandBtnFooter")?.addEventListener("click", () => {
  externalCommandDialog?.close();
});
document.getElementById("copyExternalCommandBtn")?.addEventListener("click", async () => {
  if (!externalCommandText) return;
  try {
    await navigator.clipboard.writeText(externalCommandText.textContent || "");
    setText("portalWelcome", "Comando copiado al portapapeles.");
  } catch (error) {
    setText("portalWelcome", "No se pudo copiar el comando.");
  }
});

loadPortal();

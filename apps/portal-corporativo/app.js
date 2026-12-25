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
    title: "SysproElearning · Tutorials",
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

const ROADMAP_MODULES = [
  {
    code: "server-ia",
    title: "ServerIA",
    description: "Gateway multi-modelo, cinco agentes especializados, DBA read-only y frontera híbrida auditada.",
    image: "assets/modules/server-ia.svg",
    progress: 78,
  },
  {
    code: "security-ia",
    title: "SecurityIA",
    description: "Auditoría read-only con 36 reglas, 336 pruebas y piloto real sobre Entra ID.",
    image: "assets/modules/security-ia.svg",
    progress: 64,
  },
  {
    code: "migracion-db",
    title: "Migración de Base de Datos",
    description: "Dependencias, cutover, pruebas, rollback y seguimiento de migración.",
    image: "assets/modules/respaldos.svg",
    progress: 61,
  },
  {
    code: "mensajes-sri",
    title: "Mensajes SRI",
    description: "Documentos electrónicos, estados SRI, reprocesos y notificaciones.",
    image: "assets/modules/documentos.svg",
    progress: 74,
  },
  {
    code: "gestion-credito",
    title: "Gestión de Créditos",
    description: "Cartera, vencimientos, cobranza, estados de cuenta y correos.",
    image: "assets/modules/finanzas.svg",
    progress: 58,
  },
  {
    code: "eventos-syspro",
    title: "Eventos SYSPRO",
    description: "Jobs, triggers, reportes y alertas automáticas de crédito y producción.",
    image: "assets/modules/produccion.svg",
    progress: 75,
  },
  {
    code: "transformacion-digital",
    title: "Accesos Digitales",
    description: "Programa de transformación digital: procesos, portales, IA, controles y hoja de ruta de 12 meses.",
    image: "assets/modules/transformacion-digital.svg",
    progress: 34,
  },
  {
    code: "pnc-calidad",
    title: "PNC y Calidad en Planta",
    description: "Gestión de producto no conforme, inspecciones, disposiciones, evidencia y cierre en piso.",
    image: "assets/modules/calidad.svg",
    progress: 46,
  },
  {
    code: "control-produccion",
    title: "Control de Producción",
    description: "Informes del operador, ejecución en SYSPRO y transferencias controladas entre bodegas.",
    image: "assets/modules/control-produccion.svg",
    progress: 41,
  },
  {
    code: "planificacion-produccion",
    title: "Planificación y Control de Producción",
    description: "Plan semanal por pedidos, aprobación, seguimiento, alertas, reemplazos y cumplimiento.",
    image: "assets/modules/planificacion-produccion.svg",
    progress: 38,
  },
  {
    code: "programacion-multiagente",
    title: "DevEngine · Programación Multiagente",
    description: "Motor autónomo de desarrollo con pipeline multiagente, autooptimización, QA, memoria y dashboard.",
    image: "assets/modules/devengine-flujo-funcional.png",
    progress: 86,
  },
];

const MODULE_HELP = {
  COMERCIALIA: {
    body: "Analiza venta, presupuesto, margen, clientes y agrupaciones comerciales usando el DW autorizado.",
    flow: "Portal Corporativo|Validar SSO|Inteligencia Comercial|DW comercial|KPIs y detalle dinámico",
    result: "Decidir precio, volumen, margen y seguimiento comercial.",
  },
  COTIZADOR: {
    body: "Estima el costo industrial de un producto, explota el BOM y calcula escenarios de cotización.",
    flow: "Portal Corporativo|Validar SSO|Cotizador con IA|SYSPRO BOM y tarifas|Costo, margen y revisión",
    result: "Cotizar con costo trazable y escenarios revisables.",
  },
  TUTORIALS: {
    body: "Publica la biblioteca documental de SYSPRO y permite consultar manuales y guías con búsqueda asistida.",
    flow: "Portal Corporativo|Validar SSO|SysproElearning|Índice documental|Guías y respuestas asistidas",
    result: "Capacitar usuarios y resolver dudas con documentación oficial.",
  },
  RESPALDOS_SYSPRO: {
    body: "Monitorea respaldos, restauraciones, cronogramas, salud y bitácoras de las bases SYSPRO.",
    flow: "Portal Corporativo|Validar SSO|Respaldos|Agente SQL Server|Estado, alertas e historial",
    result: "Detectar fallas de respaldo y controlar recuperación.",
  },
  RRHH_ASISTENTE_IA: {
    body: "Abre el asistente inteligente de RRHH para consultar y analizar los datos del portal humano.",
    flow: "Portal Corporativo|Validar SSO|RRHH Simulación|Asistente IA|Consulta y respuesta contextual",
    result: "Consultar nómina, personal y escenarios en lenguaje natural.",
  },
  COMPRAS: {
    body: "Gestiona proveedores, órdenes y control operativo de compras.",
    flow: "Portal Corporativo|Validar SSO|Compras|Proveedores y órdenes|Seguimiento operativo",
    result: "Controlar abastecimiento y estado de órdenes.",
  },
  RRHH_SIMULACION: {
    body: "Simula nómina, presupuesto, personal y escenarios laborales.",
    flow: "Portal Corporativo|Validar SSO|RRHH Simulación|Datos de personal y nómina|KPIs y simulaciones",
    result: "Evaluar costo laboral y escenarios de personal.",
  },
  BG_PYG: {
    body: "Consolida balance, resultados, flujo y desempeño financiero.",
    flow: "Portal Corporativo|Validar SSO|Finanzas|Mayores y estados|KPIs y análisis",
    result: "Explicar resultado, liquidez y desviaciones financieras.",
  },
  SYSPROMOM: {
    body: "Publica programación, carga, BackOrder y seguimiento de manufactura.",
    flow: "Portal Corporativo|Validar SSO|Manufactura|SYSPRO MOM|Programación y carga",
    result: "Priorizar producción y detectar restricciones.",
  },
  MARCACION_7TIME: {
    body: "Controla asistencia, horarios, marcaciones y comparación de jornadas.",
    flow: "Portal Corporativo|Validar SSO|Marcación 7 Time|Relojes y programación|Asistencia y novedades",
    result: "Auditar jornadas y gestionar asistencia.",
  },
  DOCUMENTOS_ELECTRONICOS: {
    body: "Monitorea documentos electrónicos, estados SRI, correos y reprocesos.",
    flow: "Portal Corporativo|Validar SSO|Documentos Electrónicos|DW y consulta SRI|Estado y alertas",
    result: "Asegurar autorización y entrega de comprobantes.",
  },
  SIMULADOR_COSTOS: {
    body: "Analiza Cost Driver REAL, tasas, WIP y escenarios de absorción industrial.",
    flow: "Portal Corporativo|Validar SSO|Cost Driver|WIP, horas y tasas|Costo y escenarios",
    result: "Entender costo real, absorción y variaciones.",
  },
};

const ROADMAP_HELP = {
  "server-ia": {
    body: "Opera un gateway multi-modelo con aliases, cinco agentes, herramientas aisladas y consultas DBA read-only sobre Odoo.",
    flow: "Clientes y harness|Gateway /api y /v1|Aliases locales + frontera|Agentes y ToolBroker|Servicios auditados",
    result: "Centralizar IA local y externa con límites, evidencia, costo y aprobación humana.",
  },
  "security-ia": {
    body: "Recolecta evidencia de Entra ID, Graph y Exchange Online, la evalúa con 36 reglas y conserva hallazgos auditables.",
    flow: "Entra y Graph|Solo lectura|Normalización y redacción|36 reglas y marcos|Hallazgos y PostgreSQL",
    result: "Medir cumplimiento y riesgos sin modificar los sistemas auditados.",
  },
  "migracion-db": {
    body: "Modela dependencias, validaciones, cutover, rollback y compuertas de la migración de bases de datos.",
    flow: "Inventario AS-IS|Dependencias|Validación y pruebas|Cutover controlado|Postcheck y evidencia",
    result: "Ejecutar migraciones con riesgo controlado y seguimiento auditable.",
  },
  "mensajes-sri": {
    body: "Integra documentos electrónicos, estados SRI, reprocesos, alertas y notificaciones en un seguimiento operativo.",
    flow: "Odoo y SRI|DW de documentos|Portal y monitoreo|Alertas y correo|Reproceso y auditoría",
    result: "Detectar documentos pendientes o rechazados y coordinar su corrección.",
  },
  "gestion-credito": {
    body: "Modela cartera, aging, vencimientos, cobranza, estados de cuenta y comunicaciones al cliente.",
    flow: "SYSPRO CxC|Clasificación de cartera|Gestor de cobranza|Estado de cuenta y correo|Seguimiento y recuperación",
    result: "Priorizar cobranza, reducir mora y automatizar comunicaciones.",
  },
  "eventos-syspro": {
    body: "Opera triggers, jobs y reportes automáticos de crédito, cobranza, márgenes, costos y nuevos productos.",
    flow: "SQL Agent|Procedimiento SQL|PowerShell y PDF|Database Mail|Bitácora y portal de seguimiento",
    result: "Convertir eventos del ERP en alertas oportunas y evidencia operativa.",
  },
  "transformacion-digital": {
    body: "Accesos Digitales conecta estrategia, procesos, datos, portales, IA, controles internos y auditoría en un plan transversal de doce meses.",
    flow: "Antecedentes y estrategia|Procesos y datos|Portales e IA|Controles y auditoría|Plan anual por área",
    result: "Convertir las capacidades digitales en procesos controlados que generan valor medible en todas las áreas.",
  },
  "pnc-calidad": {
    body: "Gestiona inspecciones, producto no conforme, disposición, acciones correctivas, evidencia y cierre en planta.",
    flow: "Orden y lote|Inspección en planta|PNC y disposición|Acción correctiva|Cierre y aprendizaje",
    result: "Contener y corregir no conformidades con trazabilidad y menores pérdidas.",
  },
  "control-produccion": {
    body: "Captura el informe del operador, valida cantidades y tiempos, registra el avance en SYSPRO y ejecuta transferencias.",
    flow: "Orden y operación|Informe del operador|Validación|Registro SYSPRO|Transferencias entre bodegas",
    result: "Cerrar el ciclo de piso al ERP con inventario, avance y trazabilidad confiables.",
  },
  "planificacion-produccion": {
    body: "Construye el plan semanal desde los pedidos, lo aprueba, controla ejecución, alerta desvíos y evalúa el cierre.",
    flow: "Pedidos y capacidad|Plan semanal|Aprobación|Seguimiento y alertas|Reemplazos|Cumplimiento semanal",
    result: "Cumplir el plan con desviaciones visibles, reemplazos controlados y desempeño medible.",
  },
  "programacion-multiagente": {
    body: "DevEngine convierte un requerimiento natural en software mediante Intake, Pre-Flight, Codex, Cline, Guardrails, Workspace, Test Runner, Architecture Validator, QA y Manager.",
    flow: "Requerimiento|Intake y Pre-Flight|Codex y Cline|Guardrails y Workspace|Pruebas, arquitectura y QA|Manager y autooptimización",
    result: "Generar, validar y mejorar software de forma iterativa con trazabilidad, score, memoria y conservación del mejor resultado.",
  },
};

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
  modulesGrid.classList.add("focus-group");

  setText(
    "moduleCount",
    `${modules.length} activos · ${ROADMAP_MODULES.length} en construcción`,
  );
  const activeCards = modules.length
    ? modules.map((module) => {
      const help = MODULE_HELP[module.code] || {
        body: module.description,
        flow: `Portal Corporativo|Validar SSO|${module.title}|Portal publicado`,
        result: "Acceder al módulo con continuidad visual y de sesión.",
      };
      return `
      <a class="module-dashboard-card focusable-block" href="/portal/abrir/${encodeURIComponent(module.code)}"
         data-portal-code="${escapeHtml(module.code)}"
         data-help-title="${escapeHtml(module.title)}"
         data-help-body="${escapeHtml(help.body)}"
         data-help-flow="${escapeHtml(help.flow)}"
         data-help-result="${escapeHtml(help.result)}"
         data-help-status="Portal publicado y operativo">
        <img class="module-card-image" src="${escapeHtml(module.image)}" alt="${escapeHtml(module.title)}">
        <div class="module-card-copy">
          <strong>${escapeHtml(module.title)}</strong>
          <span>${escapeHtml(module.description)}</span>
          <div class="module-card-meta"><span>Ir al portal</span><span>→</span></div>
        </div>
      </a>
    `;
    }).join("")
    : `<div class="module-empty">No tienes dashboards funcionales autorizados.</div>`;
  const roadmapCards = ROADMAP_MODULES.map((module) => {
    const help = ROADMAP_HELP[module.code];
    return `
    <a class="module-dashboard-card is-roadmap focusable-block" href="roadmap.html?proyecto=${encodeURIComponent(module.code)}"
       data-roadmap-code="${escapeHtml(module.code)}"
       data-help-title="${escapeHtml(module.title)}"
       data-help-body="${escapeHtml(help.body)}"
       data-help-flow="${escapeHtml(help.flow)}"
       data-help-result="${escapeHtml(help.result)}"
       data-help-status="${module.progress}% de avance">
      <div class="module-card-image-wrap">
        <img class="module-card-image" src="${escapeHtml(module.image)}" alt="${escapeHtml(module.title)}">
        <span class="module-roadmap-badge">${module.progress}% avance</span>
      </div>
      <div class="module-card-copy">
        <strong>${escapeHtml(module.title)}</strong>
        <span>${escapeHtml(module.description)}</span>
        <div class="module-card-progress" aria-label="${module.progress}% de avance">
          <i style="width:${module.progress}%"></i>
        </div>
        <div class="module-card-meta"><span>Ver ruta de construcción</span><span>→</span></div>
      </div>
    </a>
  `;
  }).join("");
  modulesGrid.innerHTML = `${activeCards}
    <div class="module-roadmap-divider">
      <div>
        <span>PORTAFOLIO EN CONSTRUCCIÓN</span>
        <strong>Modelados y en avance · abrir para ver alcance, arquitectura y porcentaje</strong>
      </div>
      <b>${ROADMAP_MODULES.length} iniciativas</b>
    </div>
    ${roadmapCards}`;

  nav.innerHTML = [
    '<a class="active" href="/portal-corporativo/">Inicio</a>',
    ...modules.map(
      (module) =>
        `<a href="/portal/abrir/${encodeURIComponent(module.code)}" data-portal-code="${escapeHtml(module.code)}" title="${escapeHtml(module.title)}">${escapeHtml(module.title)}</a>`,
    ),
    '<a href="roadmap.html" title="Iniciativas en construcción">Portafolio en construcción</a>',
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

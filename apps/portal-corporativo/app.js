const LOGIN_URL =
  "/apps/accesos-menues/frontend/index.html?return_to=%2Fportal-corporativo%2F";

const clock = document.getElementById("clock");
const date = document.getElementById("date");
const modulesGrid = document.getElementById("portalModules");
const notificationsList = document.getElementById("portalNotifications");
const quickActions = document.getElementById("portalQuickActions");
const bottomActions = document.getElementById("portalBottomActions");
const statusStack = document.getElementById("portalStatusStack");
const securityList = document.getElementById("portalSecurityList");
const nav = document.getElementById("portalNav");
const launchStatus = document.getElementById("portalLaunchStatus");
const primaryLaunch = document.querySelector('[data-target="accesos-menues"]');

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

function renderClock() {
  const now = new Date();
  setText("clock", now.toLocaleTimeString("es-EC", {
    hour: "2-digit",
    minute: "2-digit",
  }));
  setText("date", now.toLocaleDateString("es-EC", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  }));
}

function showLoginAction() {
  window.location.assign(LOGIN_URL);
}

function renderUnauthenticated() {
  setText("portalWelcome", "Tu centro de acceso a portales corporativos");
  setText("portalUserName", "Sin sesion");
  setText("portalUserRole", "Acceso restringido");
  setText("portalHeroTitle", "Portal Corporativo");
  setText("portalHeroSubtitle", "Inicia sesion para consultar los accesos que tienes autorizados.");
  setText("securityModeLabel", "Sesion requerida");
  setText("portalCount", "0");
  setText("roleCount", "0");
  setText("groupCount", "0");
  setText("sessionStateValue", "Sin sesion");
  setText("sessionStateTrend", "Pendiente de autenticar");
  setText("securityModeTrend", "Contexto sin cargar");
  setText("activeUsersStat", "-");
  setText("sessionsStat", "-");
  setText("optionsStat", "-");
  setText("contextOptionsCount", "-");
  setText("contextRolesCount", "-");
  setText("portalDonutCount", "0");
  setText("launchStatus", "Inicia sesion para abrir los portales autorizados.");

  if (modulesGrid) {
    modulesGrid.innerHTML = `
      <button class="preview-module primary" type="button" data-login-url="${LOGIN_URL}">
        <strong>Iniciar sesion</strong>
        <span>La autorizacion se valida en el servidor antes de abrir cada portal.</span>
      </button>
    `;
    modulesGrid.querySelector("[data-login-url]")?.addEventListener("click", showLoginAction);
  }
  if (notificationsList) {
    notificationsList.innerHTML = `
      <div class="portal-alert neutral">
        <strong>Sin sesion validada</strong>
        <span>No se muestran accesos ni datos protegidos.</span>
      </div>
    `;
  }
  if (quickActions) quickActions.innerHTML = "";
  if (bottomActions) {
    bottomActions.innerHTML =
      '<button class="portal-action" type="button" data-login-url>Iniciar sesion</button>';
    bottomActions.querySelector("[data-login-url]")?.addEventListener("click", showLoginAction);
  }
  if (statusStack) {
    statusStack.innerHTML = `
      <div><strong>Plataforma Corporativa</strong><span>Disponible</span></div>
      <div><strong>Sesion</strong><span>No autenticada</span></div>
    `;
  }
  if (securityList) {
    securityList.innerHTML = `
      <div><strong>Autenticacion</strong><span>REQUERIDA</span></div>
      <div><strong>SECURITY-AI</strong><span>PENDIENTE DE CONTEXTO</span></div>
    `;
  }
  if (nav) {
    nav.innerHTML = `
      <a class="active" href="/portal-corporativo/">Inicio</a>
      <a href="${LOGIN_URL}">Iniciar sesion</a>
    `;
  }
  if (primaryLaunch) {
    primaryLaunch.textContent = "Iniciar sesion";
    primaryLaunch.dataset.action = "login";
  }
  const loginAction = document.getElementById("portalLoginAction");
  if (loginAction) {
    loginAction.innerHTML = "<strong>Iniciar sesion</strong><span>Autenticacion local</span>";
    loginAction.onclick = showLoginAction;
  }
}

async function authorizeAndOpen(portal) {
  const moduleWindow = window.open("about:blank", "_blank");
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
      moduleWindow?.close();
      setText("portalLaunchStatus", `Acceso denegado: ${decision.reason || "sin autorizacion"}`);
      return;
    }
    const target = new URL(
      decision.launch_url || decision.destination,
      window.location.href,
    ).toString();
    if (moduleWindow && !moduleWindow.closed) {
      moduleWindow.opener = null;
      moduleWindow.location.assign(target);
    } else {
      window.location.assign(target);
    }
    setText(
      "portalLaunchStatus",
      "Módulo abierto en una pestaña independiente. Al cerrarlo regresarás al Portal Corporativo.",
    );
  } catch (error) {
    moduleWindow?.close();
    setText("portalLaunchStatus", `No se pudo autorizar el acceso: ${error.message}`);
  }
}

function renderPortalCards(portals) {
  if (!modulesGrid) return;
  if (!portals.length) {
    modulesGrid.innerHTML = `
      <div class="portal-alert neutral">
        <strong>Sin portales autorizados</strong>
        <span>Tu usuario no tiene accesos habilitados en este momento.</span>
      </div>
    `;
    return;
  }
  modulesGrid.innerHTML = portals.map((portal, index) => `
    <button class="preview-module ${index === 0 ? "primary" : ""}" type="button" data-portal-code="${escapeHtml(portal.codigo)}">
      <strong>${escapeHtml(portal.nombre)}</strong>
      <span>${escapeHtml(portal.descripcion || `${portal.opciones?.length || 0} opcion(es) autorizada(s)`)}</span>
    </button>
  `).join("");
  modulesGrid.querySelectorAll("[data-portal-code]").forEach((button) => {
    const selected = portals.find((portal) => portal.codigo === button.dataset.portalCode);
    if (selected) button.addEventListener("click", () => authorizeAndOpen(selected));
  });
}

function renderPortalNav(portals) {
  if (!nav) return;
  nav.innerHTML = [
    '<a class="active" href="/portal-corporativo/">Inicio</a>',
    ...portals.map(
      (portal) =>
        `<a href="#" data-portal-code="${escapeHtml(portal.codigo)}" title="${escapeHtml(portal.nombre)}">${escapeHtml(portal.nombre)}</a>`,
    ),
  ].join("");
  nav.querySelectorAll("[data-portal-code]").forEach((link) => {
    const selected = portals.find((portal) => portal.codigo === link.dataset.portalCode);
    link.addEventListener("click", (event) => {
      event.preventDefault();
      if (selected) authorizeAndOpen(selected);
    });
  });
}

function renderDynamicContext(context) {
  const user = context.usuario || {};
  const roles = Array.isArray(context.roles) ? context.roles : [];
  const groups = Array.isArray(context.grupos) ? context.grupos : [];
  const portals = Array.isArray(context.portales) ? context.portales : [];
  const options = Array.isArray(context.permisos?.opciones) ? context.permisos.opciones : [];
  const notifications = Array.isArray(context.notificaciones) ? context.notificaciones : [];
  const actions = Array.isArray(context.acciones_rapidas) ? context.acciones_rapidas : [];

  setText("portalWelcome", `Bienvenido, ${user.nombre || "usuario"}`);
  setText("portalUserName", user.nombre || "Usuario");
  setText("portalUserRole", user.cargo || roles[0]?.nombre || "Usuario");
  setText("portalHeroTitle", `Bienvenido, ${user.nombre || "usuario"}`);
  setText("portalHeroSubtitle", `${user.correo || ""} · contexto verificado`);
  setText("portalVersion", `v${context.version || "0.3.0"} · Online`);
  setText("securityModeLabel", `Modo ${context.modo_seguridad || "local"}`);
  setText("portalCount", portals.length);
  setText("roleCount", roles.length);
  setText("groupCount", groups.length);
  setText("sessionStateValue", "Activa");
  setText("sessionStateTrend", "Cookie HttpOnly");
  setText("securityModeTrend", `Seguridad: ${context.modo_seguridad || "local"}`);
  setText("activeUsersStat", options.filter((option) => option.permiso === "PERMITIDO").length);
  setText("sessionsStat", options.filter((option) => option.permiso === "SOLO_LECTURA").length);
  setText("optionsStat", options.length);
  setText("contextOptionsCount", `${portals.length} portal(es)`);
  setText("contextRolesCount", `${roles.length} rol(es)`);
  setText("portalDonutCount", options.length);
  setText("launchStatus", portals.length
    ? "Selecciona un portal; la autorizacion se valida antes de abrirlo."
    : "No hay portales autorizados para tu usuario.");

  renderPortalCards(portals);
  renderPortalNav(portals);

  if (notificationsList) {
    notificationsList.innerHTML = notifications.length
      ? notifications.map((note) => `
          <div class="portal-alert ${escapeHtml(note.nivel || "info")}">
            <strong>${escapeHtml(note.titulo)}</strong>
            <span>${escapeHtml(note.detalle)}</span>
          </div>
        `).join("")
      : `
        <div class="portal-alert neutral">
          <strong>Sin novedades</strong>
          <span>No hay notificaciones disponibles.</span>
        </div>
      `;
  }

  const actionMarkup = actions.length
    ? actions.map((item) => `
        <button class="portal-action" type="button">
          <strong>${escapeHtml(item.titulo)}</strong>
          <span>${escapeHtml(item.descripcion)}</span>
        </button>
      `).join("")
    : '<span class="portal-tag">Sin acciones autorizadas</span>';
  if (quickActions) quickActions.innerHTML = actionMarkup;
  if (bottomActions) bottomActions.innerHTML = actionMarkup;

  const roleNode = document.getElementById("portalRoles");
  if (roleNode) {
    roleNode.innerHTML = roles.length
      ? roles.map((role) => `<span class="portal-tag">${escapeHtml(role.nombre || role)}</span>`).join("")
      : '<span class="portal-tag">Sin roles</span>';
  }

  if (statusStack) {
    statusStack.innerHTML = `
      <div><strong>Plataforma Corporativa</strong><span>Disponible</span></div>
      <div><strong>Sesion</strong><span>Validada</span></div>
      <div><strong>Portales autorizados</strong><span>${portals.length}</span></div>
    `;
  }
  if (securityList) {
    securityList.innerHTML = `
      <div><strong>Control local</strong><span>PERMISOS ACTIVOS</span></div>
      <div><strong>SECURITY-AI</strong><span>${escapeHtml(String(context.modo_seguridad || "disabled").toUpperCase())}</span></div>
      <div><strong>Cookie de sesion</strong><span>HTTPONLY</span></div>
    `;
  }

  const loginAction = document.getElementById("portalLoginAction");
  if (loginAction) {
    loginAction.innerHTML = "<strong>Cerrar sesion</strong><span>Finalizar la sesion actual</span>";
    loginAction.onclick = async () => {
      try {
        await fetchJson("/api/auth/logout", { method: "POST" });
      } finally {
        window.location.reload();
      }
    };
  }
  if (bottomActions) {
    const logoutButton = document.createElement("button");
    logoutButton.className = "portal-action";
    logoutButton.type = "button";
    logoutButton.textContent = "Cerrar sesion";
    logoutButton.addEventListener("click", async () => {
      try {
        await fetchJson("/api/auth/logout", { method: "POST" });
      } finally {
        window.location.reload();
      }
    });
    bottomActions.appendChild(logoutButton);
  }

  const firstPortal = portals[0];
  if (primaryLaunch && firstPortal) {
    primaryLaunch.textContent = `Abrir ${firstPortal.nombre}`;
    primaryLaunch.dataset.action = "portal";
    primaryLaunch.dataset.portalCode = firstPortal.codigo;
  }
}

async function loadSession() {
  renderClock();
  setInterval(renderClock, 1000);
  try {
    await fetchJson("/api/auth/session");
    const context = await fetchJson("/api/portal/contexto");
    renderDynamicContext(context);
  } catch (error) {
    if (error.status === 401) {
      window.location.assign(LOGIN_URL);
      return;
    }
    renderUnauthenticated();
    setText("portalLaunchStatus", `No se pudo cargar el contexto: ${error.message}`);
  }
}

if (primaryLaunch) {
  primaryLaunch.addEventListener("click", async () => {
    if (primaryLaunch.dataset.action === "login") {
      showLoginAction();
      return;
    }
    try {
      const context = await fetchJson("/api/portal/contexto");
      const code = primaryLaunch.dataset.portalCode;
      const selected = (context.portales || []).find((portal) => portal.codigo === code);
      if (selected) await authorizeAndOpen(selected);
    } catch (error) {
      setText("portalLaunchStatus", error.message);
    }
  });
}

loadSession();

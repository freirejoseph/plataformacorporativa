const LOGIN_URL =
  "/apps/accesos-menues/frontend/index.html?return_to=%2Fportal-corporativo%2F";
const ACCESS_ADMIN_URL = "/apps/accesos-menues/frontend/index.html";

const FUNCTIONAL_MODULES = [
  {
    code: "COMERCIALIA",
    title: "Ventas",
    description: "Gestion comercial, clientes, presupuesto y desempeno de ventas.",
    image: "assets/modules/ventas.svg",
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
];

const modulesGrid = document.getElementById("portalModules");
const nav = document.getElementById("portalNav");
const adminButton = document.getElementById("adminAccessButton");
const logoutButton = document.getElementById("logoutButton");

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
      setText("portalWelcome", `Acceso denegado: ${decision.reason || "sin autorizacion"}`);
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
  } catch (error) {
    moduleWindow?.close();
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
      <button class="module-dashboard-card" type="button" data-portal-code="${escapeHtml(module.code)}">
        <img class="module-card-image" src="${escapeHtml(module.image)}" alt="${escapeHtml(module.title)}">
        <div class="module-card-copy">
          <strong>${escapeHtml(module.title)}</strong>
          <span>${escapeHtml(module.description)}</span>
          <div class="module-card-meta"><span>Entrar al dashboard</span><span>→</span></div>
        </div>
      </button>
    `).join("");
    modulesGrid.querySelectorAll("[data-portal-code]").forEach((button) => {
      const module = modules.find((item) => item.code === button.dataset.portalCode);
      button.addEventListener("click", () => openPortal(module.portal));
    });
  }

  nav.innerHTML = [
    '<a class="active" href="/portal-corporativo/">Inicio</a>',
    ...modules.map(
      (module) =>
        `<a href="#" data-portal-code="${escapeHtml(module.code)}" title="${escapeHtml(module.title)}">${escapeHtml(module.title)}</a>`,
    ),
  ].join("");
  nav.querySelectorAll("[data-portal-code]").forEach((link) => {
    const module = modules.find((item) => item.code === link.dataset.portalCode);
    link.addEventListener("click", (event) => {
      event.preventDefault();
      openPortal(module.portal);
    });
  });

  if (authorized.has("ACCESOS") && adminButton) {
    adminButton.hidden = false;
    adminButton.addEventListener("click", () => openPortal(authorized.get("ACCESOS")));
  }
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
    setText("portalWelcome", `Bienvenido, ${user.nombre || "usuario"}`);
    setText("portalUserName", user.nombre || "Usuario");
    setText("portalUserRole", user.cargo || roles[0]?.nombre || "Usuario");
    setText("portalHeroTitle", `Bienvenido, ${user.nombre || "usuario"}`);
    setText("portalHeroSubtitle", `${user.correo || ""} · contexto verificado`);
    setText("portalVersion", `v${context.version || "0.3.0"} · Online`);
    setText("securityModeLabel", `Modo ${context.modo_seguridad || "local"}`);
    renderAuthorizedModules(context);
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

loadPortal();

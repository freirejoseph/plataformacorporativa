const state = { suppliers: [], orders: [], moduleContext: null };

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[char]);
}

function readCookie(name) {
  const prefix = `${name}=`;
  const item = document.cookie.split("; ").find((row) => row.startsWith(prefix));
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

function setMessage(text, isError = false) {
  const node = document.getElementById("message");
  node.textContent = text;
  node.className = `message${isError ? " error" : ""}`;
}

function renderSuppliers() {
  const body = document.getElementById("suppliersBody");
  body.innerHTML = state.suppliers.map((supplier) => `
    <tr>
      <td>${escapeHtml(supplier.codigo)}</td>
      <td>${escapeHtml(supplier.nombre)}</td>
      <td>${escapeHtml(supplier.ruc || "-")}</td>
      <td><span class="badge">${escapeHtml(supplier.estado)}</span></td>
    </tr>
  `).join("");

  const select = document.getElementById("supplierSelect");
  select.innerHTML = [
    '<option value="">Selecciona un proveedor</option>',
    ...state.suppliers
      .filter((supplier) => supplier.estado === "ACTIVO")
      .map(
        (supplier) =>
          `<option value="${escapeHtml(supplier.id)}">${escapeHtml(supplier.nombre)}</option>`,
      ),
  ].join("");
}

function nextStatus(status) {
  if (status === "BORRADOR") return ["APROBADA", "CANCELADA"];
  if (status === "APROBADA") return ["RECIBIDA", "CANCELADA"];
  return [];
}

function renderOrders() {
  const body = document.getElementById("ordersBody");
  body.innerHTML = state.orders.map((order) => {
    const next = nextStatus(order.estado)[0];
    return `
      <tr>
        <td>${escapeHtml(order.numero)}</td>
        <td>${escapeHtml(order.proveedor)}</td>
        <td>${escapeHtml(order.fecha_entrega || "-")}</td>
        <td>${escapeHtml(order.moneda)} ${Number(order.monto_total).toLocaleString("es-EC", { minimumFractionDigits: 2 })}</td>
        <td><span class="badge">${escapeHtml(order.estado)}</span></td>
        <td>
          ${next ? `<button class="action-button" type="button" data-order-id="${order.id}" data-status="${next}">${next}</button>` : "-"}
        </td>
      </tr>
    `;
  }).join("");
  body.querySelectorAll("[data-order-id]").forEach((button) => {
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        await fetchJson(`/api/compras/ordenes/${button.dataset.orderId}/estado`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ estado: button.dataset.status }),
        });
        setMessage("Estado actualizado");
        await loadData();
      } catch (error) {
        setMessage(error.message, true);
        button.disabled = false;
      }
    });
  });
}

async function loadData() {
  const [summary, suppliers, orders] = await Promise.all([
    fetchJson("/api/compras/resumen"),
    fetchJson("/api/compras/proveedores"),
    fetchJson("/api/compras/ordenes"),
  ]);
  state.suppliers = suppliers;
  state.orders = orders;
  document.getElementById("supplierCount").textContent = summary.proveedores_activos;
  document.getElementById("orderCount").textContent = summary.ordenes_totales;
  document.getElementById("openOrderCount").textContent = summary.ordenes_abiertas;
  document.getElementById("committedAmount").textContent =
    `USD ${Number(summary.monto_comprometido).toLocaleString("es-EC", { minimumFractionDigits: 2 })}`;
  renderSuppliers();
  renderOrders();
}

document.getElementById("supplierForm").onsubmit = async (event) => {
  event.preventDefault();
  const formData = new FormData(event.currentTarget);
  try {
    await fetchJson("/api/compras/proveedores", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        codigo: formData.get("codigo"),
        nombre: formData.get("nombre"),
        ruc: formData.get("ruc"),
      }),
    });
    event.currentTarget.reset();
    setMessage("Proveedor creado");
    await loadData();
  } catch (error) {
    setMessage(error.message, true);
  }
};

document.getElementById("orderForm").onsubmit = async (event) => {
  event.preventDefault();
  const formData = new FormData(event.currentTarget);
  const deliveryDate = String(formData.get("fecha_entrega") || "").trim();
  try {
    await fetchJson("/api/compras/ordenes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        numero: formData.get("numero"),
        proveedor_id: Number(formData.get("proveedor_id")),
        fecha_entrega: deliveryDate || null,
        monto_total: Number(formData.get("monto_total")),
        moneda: "USD",
      }),
    });
    event.currentTarget.reset();
    setMessage("Orden creada");
    await loadData();
  } catch (error) {
    setMessage(error.message, true);
  }
};

document.getElementById("logoutButton").onclick = async () => {
  try {
    await fetchJson("/api/auth/logout", { method: "POST" });
  } finally {
    window.location.assign("/portal-corporativo/");
  }
};

const closeCurrentPortal = () => {
  if (window.PlatformModuleBridge?.closeModule) {
    window.PlatformModuleBridge.closeModule();
  } else {
    window.location.assign("/portal-corporativo/");
  }
};
document.getElementById("closeModuleButton").onclick = closeCurrentPortal;
document.getElementById("railClosePortalButton").onclick = closeCurrentPortal;

function applyModuleAccess(context) {
  const accesses = Array.isArray(context?.accesos) ? context.accesos : [];
  const canManage = accesses.some(
    (access) =>
      access.codigo === "OP_COMPRAS_GESTION" &&
      access.puede_gestionar === true,
  );
  ["supplierForm", "orderForm"].forEach((formId) => {
    const form = document.getElementById(formId);
    if (form) form.hidden = !canManage;
  });
  document
    .querySelectorAll("[data-order-id]")
    .forEach((button) => {
      button.disabled = !canManage;
      button.hidden = !canManage;
    });
  if (!canManage) {
    setMessage("Acceso de solo lectura: no tienes permiso para modificar compras.");
  }
}

async function initialize() {
  try {
    if (window.PlatformModuleBridge?.loadModuleContext) {
      state.moduleContext = await window.PlatformModuleBridge.loadModuleContext("COMPRAS");
    } else {
      await fetchJson("/api/auth/session");
    }
    await loadData();
    if (state.moduleContext) {
      applyModuleAccess(state.moduleContext);
    }
  } catch (error) {
    if (error.status === 401) {
      window.location.assign(
        "/apps/accesos-menues/frontend/index.html?return_to=%2Fapps%2Fcompras%2Ffrontend%2Findex.html",
      );
      return;
    }
    setMessage(error.message, true);
  }
}

initialize();

(function initializePlatformModuleBridge() {
  const params = new URLSearchParams(window.location.search);
  const requestedReturn = params.get("return_to") || "";
  const safeReturn =
    requestedReturn.startsWith("/") && !requestedReturn.startsWith("//")
      ? requestedReturn
      : "/portal-corporativo/";
  let launchTicket = params.get("portal_ticket") || "";
  let validatedContext = null;

  async function parseJsonResponse(response) {
    let payload = {};
    try {
      payload = await response.json();
    } catch (error) {
      void error;
    }
    if (!response.ok) {
      const message =
        payload?.error?.message ||
        payload?.detail ||
        `HTTP ${response.status}`;
      const requestError = new Error(message);
      requestError.status = response.status;
      throw requestError;
    }
    return payload;
  }

  async function validateLaunchTicket() {
    if (!launchTicket) {
      return validatedContext;
    }
    const response = await fetch("/api/portal/launch/validate", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ticket: launchTicket }),
    });
    validatedContext = await parseJsonResponse(response);
    launchTicket = "";
    const cleanUrl = new URL(window.location.href);
    cleanUrl.searchParams.delete("portal_ticket");
    window.history.replaceState({}, "", cleanUrl.toString());
    return validatedContext;
  }

  async function loadModuleContext(portalCode) {
    if (validatedContext) {
      return validatedContext;
    }
    if (launchTicket) {
      return validateLaunchTicket();
    }
    const response = await fetch(
      `/api/portal/modulo/${encodeURIComponent(portalCode)}`,
      { credentials: "same-origin" },
    );
    validatedContext = await parseJsonResponse(response);
    return validatedContext;
  }

  function closeModule() {
    window.close();
    window.setTimeout(() => {
      window.location.assign(safeReturn);
    }, 200);
  }

  window.PlatformModuleBridge = {
    validateLaunchTicket,
    loadModuleContext,
    closeModule,
    returnTo: safeReturn,
  };
})();

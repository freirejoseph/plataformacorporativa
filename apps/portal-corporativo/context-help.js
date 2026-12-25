(() => {
  const backdrop = document.createElement("div");
  backdrop.className = "context-help-backdrop";
  backdrop.hidden = true;
  backdrop.innerHTML = `
    <section class="context-help-dialog" role="dialog" aria-modal="true" aria-labelledby="contextHelpTitle">
      <header class="context-help-head">
        <div>
          <span>AYUDA CONTEXTUAL</span>
          <h2 id="contextHelpTitle"></h2>
          <small class="context-help-status" id="contextHelpStatus"></small>
        </div>
        <button class="context-help-close" id="contextHelpClose" type="button" aria-label="Cerrar ayuda">×</button>
      </header>
      <div class="context-help-body">
        <p id="contextHelpBody"></p>
        <div class="context-help-diagram-title">Esquema explicativo del flujo</div>
        <div class="context-help-diagram" id="contextHelpDiagram"></div>
        <div class="context-help-result" id="contextHelpResult"></div>
      </div>
    </section>`;
  document.body.appendChild(backdrop);

  let helpTrigger = null;

  const closeHelp = () => {
    if (backdrop.hidden) return;
    backdrop.hidden = true;
    if (helpTrigger?.isConnected) {
      helpTrigger.focus({ preventScroll: true });
    }
    helpTrigger = null;
  };

  const showHelp = (element) => {
    helpTrigger = element;
    document.getElementById("contextHelpTitle").textContent =
      element.dataset.helpTitle || "Ayuda contextual";
    document.getElementById("contextHelpStatus").textContent =
      element.dataset.helpStatus || "Bloque informativo";
    document.getElementById("contextHelpBody").textContent =
      element.dataset.helpBody || "Este bloque muestra información del portal.";
    const diagram = document.getElementById("contextHelpDiagram");
    const steps = String(element.dataset.helpFlow || "")
      .split("|")
      .map((item) => item.trim())
      .filter(Boolean);
    diagram.innerHTML = steps
      .map(
        (step, index) =>
          `<div class="context-help-node"><b>${index + 1}</b>${step
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")}</div>`,
      )
      .join("");
    document.getElementById("contextHelpResult").textContent =
      element.dataset.helpResult || "Resultado esperado del bloque.";
    backdrop.hidden = false;
    document.getElementById("contextHelpClose").focus();
  };

  const clearFocus = (group) => {
    if (!group) return;
    group.classList.remove("has-focus");
    group
      .querySelectorAll(":scope > .focusable-block")
      .forEach((block) => block.classList.remove("is-focused"));
  };

  const focusBlock = (block) => {
    const group = block.closest(".focus-group");
    if (!group) return;
    group.classList.add("has-focus");
    group
      .querySelectorAll(":scope > .focusable-block")
      .forEach((candidate) =>
        candidate.classList.toggle("is-focused", candidate === block),
      );
  };

  document.addEventListener("pointerover", (event) => {
    const block = event.target.closest(".focusable-block");
    if (block) focusBlock(block);
  });

  document.addEventListener("pointerout", (event) => {
    const block = event.target.closest(".focusable-block");
    if (!block) return;
    const group = block.closest(".focus-group");
    const nextBlock = event.relatedTarget?.closest?.(".focusable-block");
    if (nextBlock && nextBlock.closest(".focus-group") === group) return;
    clearFocus(group);
  });

  document.addEventListener("focusin", (event) => {
    const block = event.target.closest(".focusable-block");
    if (block) focusBlock(block);
  });

  document.addEventListener("focusout", (event) => {
    const block = event.target.closest(".focusable-block");
    if (!block) return;
    const group = block.closest(".focus-group");
    const nextBlock = event.relatedTarget?.closest?.(".focusable-block");
    if (nextBlock && nextBlock.closest(".focus-group") === group) return;
    clearFocus(group);
  });

  document.addEventListener("contextmenu", (event) => {
    const target = event.target.closest("[data-help-title]");
    if (!target) return;
    event.preventDefault();
    showHelp(target);
  });

  document.addEventListener("click", (event) => {
    if (event.target === backdrop) closeHelp();
  });
  document
    .getElementById("contextHelpClose")
    .addEventListener("click", closeHelp);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeHelp();
  });
})();

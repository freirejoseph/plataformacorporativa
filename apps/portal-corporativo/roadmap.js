const ROADMAPS = {
  "server-ia": {
    title: "ServerIA",
    kicker: "INFRAESTRUCTURA DE INTELIGENCIA ARTIFICIAL",
    summary:
      "Plataforma local para centralizar modelos, aliases, agentes, herramientas y servicios de IA corporativos sin exponer infraestructura sensible.",
    progress: 61,
    status: "Gateway operativo · servicios avanzados en construcción",
    metrics: [
      ["Gateway", "Operativo", "Contrato /api y /v1 con Ollama local"],
      ["Aliases", "3 activos", "reasoner, embedding y local_coder"],
      ["Pruebas", "Cubiertas", "Timeout, cola, streaming, tools y embeddings"],
      ["Pendiente", "RAG + escritura", "Vectorial, migraciones y proveedor frontera"],
    ],
    flow: [
      ["Clientes LAN", "Consumen modelos mediante aliases controlados."],
      ["Gateway local", "Autentica, limita concurrencia, encola y registra solicitudes."],
      ["Ollama", "Ejecuta modelos locales publicados en el servidor."],
      ["Herramientas y datos", "Acceso controlado a código, documentos y consultas autorizadas."],
      ["Servicios IA", "Asistentes analíticos, documentales y agentes de negocio."],
    ],
    phases: [
      ["Infraestructura y storage", 92, "NVMe dedicado, volúmenes y capacidad operativa."],
      ["Gateway y aliases", 84, "Contratos, seguridad, colas y modelos publicados."],
      ["Roles y agentes", 72, "Analista, arquitecto, programador, QA y DBA en sandbox."],
      ["Datos y consultas DBA", 64, "Odoo 8 y 19 en transacciones read-only."],
      ["RAG y memoria", 34, "Indexación documental y recuperación contextual."],
      ["Portal de administración", 22, "Observabilidad, catálogo y control de servicios."],
    ],
    deliverables: [
      ["Gateway corporativo", "Un único punto de acceso, límites y trazabilidad."],
      ["Catálogo de modelos", "Aliases estables sin exponer nombres físicos."],
      ["Agentes especializados", "Roles con herramientas aisladas y auditoría."],
      ["Índice RAG", "Conocimiento interno consultable con permisos."],
      ["Observabilidad", "Latencia, cola, errores, consumo y capacidad."],
      ["Portal de control", "Estado de modelos, tokens, agentes y salud."],
    ],
    next: "Aprobar roles DBA dedicados, cerrar índice RAG y diseñar el portal de operación.",
  },
  "security-ia": {
    title: "SecurityIA",
    kicker: "AUDITORÍA CORPORATIVA DE SOLO LECTURA",
    summary:
      "Recolecta evidencia de Entra ID, Microsoft Graph y Exchange Online, la normaliza, evalúa reglas y conserva hallazgos auditables en PostgreSQL.",
    progress: 56,
    status: "Prototipo validado · piloto real en curso",
    metrics: [
      ["Pruebas", "336", "Cobertura sin red ni credenciales reales"],
      ["Modo", "Solo lectura", "Solo GET/HEAD y una búsqueda Graph en lista blanca"],
      ["Dominio piloto", "Entra + Exchange", "Permisos acotados por perfiles"],
      ["Persistencia", "PostgreSQL", "Hallazgos, evidencia y seguimiento"],
    ],
    flow: [
      ["Entra ID y Graph", "Identidades, roles privilegiados, políticas y Exchange."],
      ["Recolector GET", "Consulta endpoints permitidos y bloquea escrituras."],
      ["Normalización", "Evidencia común, redacción de secretos y contexto."],
      ["Motor de reglas", "Cumplimiento, severidad y conclusión de hallazgos."],
      ["Hallazgos + PostgreSQL", "Historial, seguimiento, reporte y control operativo."],
    ],
    phases: [
      ["Contrato y recolección", 86, "Endpoints, allowlist, redacción y diagnóstico."],
      ["Reglas y evidencia", 78, "Evaluación determinista y explicabilidad."],
      ["Hallazgos y base", 82, "Persistencia, estados, resumen y purga."],
      ["Piloto Entra y Exchange", 48, "App roles mínimos y primera conexión real."],
      ["Monitoreo productivo", 26, "Ejecución programada, alertas y respuesta."],
      ["Portal y seguimiento", 18, "Bandeja de riesgos, responsables y remediación."],
    ],
    deliverables: [
      ["Inventario de identidades", "Cuentas, privilegios, grupos y exposición."],
      ["Motor de cumplimiento", "Reglas versionadas y evidencia asociada."],
      ["Bandeja de hallazgos", "Criticidad, historial y seguimiento responsable."],
      ["Reportes ejecutivos", "Postura de seguridad y tendencia."],
      ["Alertas", "Cambios críticos y hallazgos que requieren atención."],
      ["Portal SecurityIA", "Visión consolidada y operación de auditoría."],
    ],
    next: "Completar el piloto real de permisos, estabilizar recolección y construir la bandeja de hallazgos.",
  },
  "migracion-db": {
    title: "Migración de Base de Datos",
    kicker: "GOBIERNO Y CUTOVER DE INFRAESTRUCTURA DE DATOS",
    summary:
      "Modela inventario, dependencias, validaciones, secuencia de cutover, rollback y evidencia para ejecutar migraciones con compuertas controladas.",
    progress: 61,
    status: "Arquitectura y cutover modelados · automatización parcial",
    metrics: [
      ["Inventario", "AS-IS", "Servidores, bases, jobs y dependencias"],
      ["Método", "Por fases", "Compuertas NO-GO / GO con evidencia"],
      ["Riesgo", "Controlado", "Rollback y validación previstos"],
      ["Portal", "En diseño", "Seguimiento visual de tareas y compuertas"],
    ],
    flow: [
      ["Inventario AS-IS", "Servidores, motores, jobs, enlaces y dependencias."],
      ["Diseño y dependencias", "Secuencia, responsables, riesgos y compatibilidad."],
      ["Validación y pruebas", "Dry-run, preflight, ensayos y criterios de salida."],
      ["Cutover controlado", "Ventana, congelamiento, ejecución y compuertas."],
      ["Postcheck y evidencia", "Validación funcional, rollback y cierre auditable."],
    ],
    phases: [
      ["Inventario y línea base", 86, "Mapa AS-IS y dependencias conocidas."],
      ["Diseño y riesgos", 78, "Arquitectura objetivo y matriz de impacto."],
      ["Pruebas y cutover", 72, "Dry-run, rollback y compuertas documentadas."],
      ["Automatización", 55, "Asistentes y validaciones repetibles."],
      ["Operación productiva", 48, "Ejecución controlada y soporte."],
      ["Portal de seguimiento", 24, "Tablero de fases, tareas, riesgos y evidencia."],
    ],
    deliverables: [
      ["Mapa de dependencias", "Aplicaciones, bases, jobs, puertos y responsables."],
      ["Runbook de cutover", "Pasos, ventanas, compuertas y rollback."],
      ["Evidencia automática", "Logs, validaciones y estado de cada tarea."],
      ["Portal de migración", "Semáforo por fase, avance y bloqueos."],
      ["Control de riesgos", "Issues, mitigaciones y decisiones."],
      ["Cierre auditable", "Comparación pre/post y firma de aceptación."],
    ],
    next: "Convertir el plan de cutover en un tablero de seguimiento con tareas y compuertas en tiempo real.",
  },
  "mensajes-sri": {
    title: "Mensajes SRI",
    kicker: "DOCUMENTOS ELECTRÓNICOS Y SEGUIMIENTO TRIBUTARIO",
    summary:
      "Integra documentos electrónicos, estados SRI, alertas, correo, reprocesos y evidencia operativa en un seguimiento confiable.",
    progress: 74,
    status: "DW y portal operativo · canal de seguimiento en consolidación",
    metrics: [
      ["Portal actual", "v1.4.9", "Documentos, SRI, alertas y accesos"],
      ["DW", "PostgreSQL", "Aprobados indexados para respuesta inmediata"],
      ["Consulta SRI", "Tiempo real", "Pendientes y no aprobados"],
      ["Pendiente", "Notificaciones", "Reglas de aviso y seguimiento ejecutivo"],
    ],
    flow: [
      ["Odoo FE / Encore", "Facturas, autorizaciones, eventos y estados."],
      ["SRI", "Consulta y confirmación oficial de autorización."],
      ["DW de documentos", "Aprobados, artefactos, XML y RIDE."],
      ["Portal y alertas", "Búsqueda, filtros, correos y reprocesos."],
      ["Seguimiento", "Pendientes, responsables, tendencia y cierre."],
    ],
    phases: [
      ["Conectores Odoo y SRI", 90, "Lectura, consulta y estados oficiales."],
      ["DW y artefactos", 88, "Indexación de aprobados y caché documental."],
      ["Reglas y reprocesos", 78, "Reenvío, correo y control autorizado."],
      ["Portal operativo", 86, "Documentos, procesos, alertas y accesos."],
      ["Notificaciones", 66, "Envío y seguimiento de novedades."],
      ["Analítica predictiva", 36, "Tendencias de rechazo y riesgo operativo."],
    ],
    deliverables: [
      ["Monitor documental", "Estado por tipo, empresa y número."],
      ["Procesos SRI", "Cola, autorizados, devueltos y tiempos."],
      ["DW de aprobados", "Consulta inmediata sin depender de Odoo."],
      ["Alertas y correo", "Avisos de rechazo, pendientes y reproceso."],
      ["Auditoría de cambios", "Trazabilidad de envíos y acciones."],
      ["Seguimiento gerencial", "Cumplimiento, tendencia y responsables."],
    ],
    next: "Consolidar notificaciones y un seguimiento gerencial de pendientes y rechazos.",
  },
  "gestion-credito": {
    title: "Gestión de Créditos",
    kicker: "CARTERA, COBRANZA Y COMUNICACIÓN CON EL CLIENTE",
    summary:
      "Modela cartera por cliente y vendedor, aging, vencimientos, priorización de cobranza, estados de cuenta y correos automáticos.",
    progress: 58,
    status: "Requerimientos y maqueta avanzados · portal operativo pendiente",
    metrics: [
      ["KPIs definidos", "14", "Saldo, vencido, aging, clientes y riesgo"],
      ["Clasificación", "A / B / C / D", "Semáforo por porcentaje vencido"],
      ["Maqueta", "HTML + Desktop", "Dashboard y navegación modelados"],
      ["Automatización", "Eventos SYSPRO", "Cartera y cobranza ya generan correos"],
    ],
    flow: [
      ["SYSPRO CxC", "Facturas, pagos, términos, clientes, vendedores y correo."],
      ["Clasificación", "Aging, vencido, riesgo y prioridad de cobranza."],
      ["Gestor de crédito", "Bandeja, seguimiento y acciones del responsable."],
      ["Estado de cuenta", "PDF, impresión y correo al cliente."],
      ["Portal de seguimiento", "Cartera, gestión, resultados y auditoría."],
    ],
    phases: [
      ["Requerimientos y KPIs", 88, "Reglas, indicadores, mockups y arquitectura."],
      ["Modelo SQL / SYSPRO", 70, "Fuentes CxC, aging, clientes y vendedores."],
      ["Prototipo Desktop", 52, "Navegación, widgets y acciones principales."],
      ["Maqueta HTML", 74, "Dashboard visual y componente de cartera."],
      ["Correos y PDF", 58, "Plantillas, adjuntos y seguimiento."],
      ["Portal operativo", 28, "Cobranza web, permisos y auditoría."],
    ],
    deliverables: [
      ["Dashboard de cartera", "KPIs, aging, vendedores y clientes críticos."],
      ["Bandeja de cobranza", "Prioridades, responsables y próxima acción."],
      ["Estado de cuenta", "PDF e impresión con marca corporativa."],
      ["Correos al cliente", "Recordatorios, mora y estados de cuenta."],
      ["Gestión y promesas", "Seguimiento, compromisos y recuperación."],
      ["Portal de seguimiento", "Resultado de gestión y trazabilidad."],
    ],
    emails: [
      {
        type: "Estado de cuenta",
        to: "Cliente · correo registrado en ArCustomer",
        subject: "Estado de cuenta PLASTIEMPAQUES · {{cliente}} · corte {{fecha}}",
        body:
          "Adjunta el estado de cuenta PDF con saldo total, corriente, vencido y bandas de aging. Incluye resumen por factura, fecha de vencimiento y medio de contacto.",
      },
      {
        type: "Recordatorio preventivo",
        to: "Cliente con facturas próximas a vencer",
        subject: "Recordatorio de vencimiento · facturas {{lista_facturas}}",
        body:
          "Avisa antes del vencimiento, muestra el importe pendiente y solicita confirmación de pago o identificación de la transferencia.",
      },
      {
        type: "Aviso de mora",
        to: "Cliente crítico y responsable comercial",
        subject: "Cartera vencida · {{cliente}} · {{dias_mora}} días",
        body:
          "Prioriza saldo vencido, factura más antigua, días de atraso y acción requerida. Puede escalar a jefatura y vendedor responsable.",
      },
      {
        type: "Resumen diario de cobranza",
        to: "Jefatura de Crédito y Cobranza",
        subject: "Gestión diaria de cobranza · {{fecha}}",
        body:
          "Resume lo exigible del día, cobrado, pendiente, arrastre anterior, eficiencia y clientes que requieren gestión inmediata.",
      },
      {
        type: "Informe semanal de cartera",
        to: "Gerencia, Finanzas y responsables comerciales",
        subject: "Informe semanal de cartera al {{fecha_corte}}",
        body:
          "Envía PDF de dos páginas con cartera, aging, vencimientos, recuperación, ranking de vendedores y clientes críticos.",
      },
      {
        type: "Cierre mensual de cartera",
        to: "Gerencia y Finanzas",
        subject: "Informe mensual de cartera · {{mes}}",
        body:
          "Consolida mes anterior completo, reconciliación contable, aging, evolución, mora y desempeño por vendedor.",
      },
    ],
    next: "Definir plantillas finales de correo, permisos por rol y el flujo web de cobranza y promesas.",
  },
  "eventos-syspro": {
    title: "Eventos SYSPRO",
    kicker: "AUTOMATIZACIÓN OPERATIVA SOBRE ENCOREPLASTI1",
    summary:
      "Convierte eventos SQL en reportes, alertas y PDF enviados por Database Mail, con bitácora y reconciliación antes del envío.",
    progress: 75,
    status: "7 eventos activos · 1 en diseño · portal de seguimiento incipiente",
    metrics: [
      ["Eventos activos", "7 de 8", "Cartera, SRI, costos, márgenes y productos"],
      ["Arquitectura", "SQL + PowerShell", "Cálculo, PDF, correo y bitácora"],
      ["Envío", "Database Mail", "Perfil CorreoPlastiempaques"],
      ["Portal seguimiento", "25%", "Diseño funcional y de datos"],
    ],
    flow: [
      ["SQL Agent Job", "Despierta el evento en la agenda configurada."],
      ["Procedimiento SQL", "Calcula, valida, construye HTML y controla reconciliaciones."],
      ["PowerShell + Chrome", "Renderiza el PDF y aplica preflight de páginas."],
      ["Database Mail", "Envía correo y adjunto al grupo destinatario."],
      ["Bitácora + seguimiento", "MailLog, historial, resultado y portal futuro."],
    ],
    phases: [
      ["Esquema SQL y triggers", 92, "Tablas, procedimientos, jobs y rollback."],
      ["Eventos operativos", 88, "Siete eventos activos o en producción controlada."],
      ["Jobs y PowerShell", 86, "Orquestación, render y preflight."],
      ["Correo y bitácoras", 82, "Database Mail y MailLog por evento."],
      ["Reconciliación y alertas", 76, "Controles antes de enviar y escalamiento."],
      ["Portal de seguimiento", 25, "Estado, ejecuciones, errores y responsables."],
    ],
    events: [
      ["Cartera Semanal", "Activo", 92, "Lunes · PDF 2 páginas"],
      ["Cartera Mensual", "Activo", 90, "Primer día hábil · PDF"],
      ["Reporte Superintendencia", "Activo", 88, "Trimestral · PDF"],
      ["Cobranza Diaria", "En pruebas", 68, "Diario 07:00 · análisis y PDF"],
      ["Gestión Diaria de Cobranza", "Diseño", 25, "Orden de trabajo · mockup"],
      ["Costos Excedidos", "Activo", 90, "Trigger WIP · alerta y traza"],
      ["Márgenes", "Activo", 86, "Trigger ArTrnDetail · alerta"],
      ["Nuevo Producto", "Activo", 95, "Trigger InvMaster · SQL + correo"],
    ],
    comparison: [
      ["Esquema, jobs y eventos", 88, "events"],
      ["Portal de seguimiento", 25, "portal"],
    ],
    deliverables: [
      ["Eventos automáticos", "Cartera, cobranza, margen, costo y producto."],
      ["PDF y correos", "Render controlado y evidencia adjunta."],
      ["Bitácoras", "MailLog y resultados por ejecución."],
      ["Portal de seguimiento", "Estado, historial, errores y reintentos."],
      ["Alertas operativas", "Fallas, desviaciones y envíos no conformes."],
      ["Gobierno de eventos", "Responsables, agenda, versiones y rollback."],
    ],
    next: "Construir el esquema de seguimiento: ejecuciones, duración, destinatarios, estado, error y reintento.",
  },
};

const escapeHtml = (value) =>
  String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");

const helpAttrs = (title, body, flow, result, status) =>
  `data-help-title="${escapeHtml(title)}" ` +
  `data-help-body="${escapeHtml(body)}" ` +
  `data-help-flow="${escapeHtml(flow)}" ` +
  `data-help-result="${escapeHtml(result)}" ` +
  `data-help-status="${escapeHtml(status)}"`;

const projectKey = new URLSearchParams(location.search).get("proyecto") || "server-ia";
const project = ROADMAPS[projectKey] || ROADMAPS["server-ia"];
const activeKey = ROADMAPS[projectKey] ? projectKey : "server-ia";

document.getElementById("roadmapTitle").textContent = project.title;
document.title = `${project.title} · Portafolio en construcción`;

const circumference = 2 * Math.PI * 46;
const dash = (project.progress / 100) * circumference;
const flowColumns = project.flow.length;

const renderFlowNode = ([title, body], index) => {
  const state = index === 0 || index === project.flow.length - 1 ? "done" : "current";
  return `
    <article class="flow-node focusable-block ${state}"
      ${helpAttrs(
        title,
        body,
        project.flow.map(([label]) => label).join("|"),
        `Participa en el resultado de ${project.title}: ${project.status}`,
        `Paso ${index + 1} de ${project.flow.length}`,
      )}>
      <b>${index + 1}</b>
      <strong>${escapeHtml(title)}</strong>
      <small>${escapeHtml(body)}</small>
    </article>`;
};

const renderPhase = ([title, value, body]) => `
  <article class="phase focusable-block ${value >= 85 ? "is-complete" : value >= 55 ? "is-current" : ""}"
    ${helpAttrs(
      title,
      body,
      `Estado actual|${title}|Avance ${value}%|Siguiente cierre de fase`,
      `Esta fase aporta ${value}% al avance de ${project.title}.`,
      `${value}% de avance`,
    )}>
    <div class="phase-head"><strong>${escapeHtml(title)}</strong><span>${value}%</span></div>
    <p>${escapeHtml(body)}</p>
    <div class="phase-track"><i style="width:${value}%"></i></div>
  </article>`;

const renderMetric = ([label, value, detail]) => `
  <article class="roadmap-metric focusable-block"
    ${helpAttrs(
      label,
      detail,
      `Fuente del dato|${label}|${value}|Indicador del proyecto`,
      `${label}: ${value}. ${detail}`,
      "Indicador de avance",
    )}>
    <span>${escapeHtml(label)}</span>
    <strong>${escapeHtml(value)}</strong>
    <small>${escapeHtml(detail)}</small>
  </article>`;

const renderDeliverable = ([title, body]) => `
  <article class="deliverable focusable-block"
    ${helpAttrs(
      title,
      body,
      `Necesidad|Diseño|Construcción|Validación|Portal ${project.title}`,
      `${title} formará parte del alcance final de ${project.title}.`,
      "Entregable planificado",
    )}>
    <strong>${escapeHtml(title)}</strong>
    <small>${escapeHtml(body)}</small>
  </article>`;

const renderCreditEmails = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Correos de Gestión de Créditos",
    "Las comunicaciones nacen de la cartera, el vencimiento, el cliente y la acción de cobranza.",
    "Cartera CxC|Regla de negocio|Plantilla de correo|PDF adjunto|Database Mail|Bitácora",
    "El cliente y los responsables reciben información consistente y auditable.",
    "Diseño funcional de correos",
  )}>
    <header>
      <div>
        <h3>Correos que genera el gestor de crédito</h3>
        <p>Plantillas modeladas a partir de cartera, vencimientos, estado de cuenta y acciones de cobranza.</p>
      </div>
    </header>
    <div class="mail-board focus-group">
      ${project.emails.map((mail) => `
        <article class="mail-card focusable-block"
          ${helpAttrs(
            mail.type,
            mail.body,
            `Dato CxC|Evaluar regla|Armar PDF / cuerpo|Enviar correo|Registrar envío`,
            `Comunicación automática para ${mail.type.toLowerCase()}.`,
            "Plantilla de correo",
          )}>
          <header>
            <span class="mail-icon">@</span>
            <div><strong>${escapeHtml(mail.type)}</strong><small>${escapeHtml(mail.to)}</small></div>
          </header>
          <div class="mail-body">
            <div class="mail-subject">Asunto: ${escapeHtml(mail.subject)}</div>
            ${escapeHtml(mail.body)}
          </div>
        </article>`).join("")}
    </div>
  </section>`;

const renderEventCharts = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Eventos SYSPRO en operación",
    "Siete eventos ya están activos o en pruebas controladas; Gestión Diaria de Cobranza permanece en diseño.",
    "Agenda SQL|Cálculo y validación|Render PDF|Database Mail|Bitácora y seguimiento",
    "Los eventos generan alertas y reportes con evidencia antes de salir del ERP.",
    `${project.progress}% de avance`,
  )}>
    <header>
      <div>
        <h3>Eventos que ya se están generando</h3>
        <p>Estado operativo, agenda y salida de cada automatización.</p>
      </div>
    </header>
    <div class="status-chart focus-group">
      ${project.events.map(([name, status, value, detail]) => `
        <div class="status-row focusable-block"
          ${helpAttrs(
            name,
            `${detail}. Estado: ${status}.`,
            `Job / Trigger|Procedimiento SQL|Validación|PowerShell o correo|Destinatarios y bitácora`,
            `${name} automatiza ${detail.toLowerCase()}.`,
            `${status} · ${value}%`,
          )}>
          <span>${escapeHtml(name)}</span>
          <div class="status-track ${status === "Diseño" ? "is-design" : ""}"><i style="width:${value}%"></i></div>
          <b>${escapeHtml(status)}</b>
        </div>`).join("")}
    </div>
  </section>
  <section class="roadmap-section" ${helpAttrs(
    "Comparación esquema versus portal",
    "El esquema SQL y los eventos están mayormente desarrollados; el portal de seguimiento es la brecha principal.",
    "Esquema SQL y eventos|Ejecución real|Evidencia y bitácora|Portal de seguimiento",
    "La brecha se cierra cuando el portal expone ejecuciones, errores, agendas y responsables.",
    "88% esquema · 25% portal",
  )}>
    <header>
      <div>
        <h3>Avance del esquema vs. portal de seguimiento</h3>
        <p>El motor de eventos está maduro; la capa de visualización y gobierno todavía es la brecha.</p>
      </div>
    </header>
    <div class="compare-bars focus-group">
      ${project.comparison.map(([label, value, tone]) => `
        <div class="compare-bar focusable-block"
          ${helpAttrs(
            label,
            tone === "events"
              ? "Incluye tablas, procedimientos, triggers, jobs, scripts y validaciones."
              : "Debe mostrar agenda, última ejecución, resultado, error, destinatarios y reintento.",
            tone === "events"
              ? "Diseño SQL|Trigger o Job|Cálculo|BD operativa"
              : "Bitácora|Portal|Semáforo|Responsable|Acción",
            tone === "events"
              ? "Base automatizada y auditable."
              : "Gobierno visual y operativo de los eventos.",
            `${value}% de avance`,
          )}>
          <span>${escapeHtml(label)}</span>
          <div class="compare-track ${tone}"><i style="width:${value}%"></i></div>
          <b>${value}%</b>
        </div>`).join("")}
    </div>
  </section>`;

const extraSection =
  activeKey === "gestion-credito"
    ? renderCreditEmails()
    : activeKey === "eventos-syspro"
      ? renderEventCharts()
      : "";

const nav = document.getElementById("roadmapNav");
nav.innerHTML = Object.entries(ROADMAPS).map(([key, item]) => `
  <a href="?proyecto=${encodeURIComponent(key)}" class="${key === activeKey ? "active" : ""}">
    ${escapeHtml(item.title)} · ${item.progress}%
  </a>`).join("");

document.getElementById("roadmapContent").innerHTML = `
  <section class="roadmap-hero" ${helpAttrs(
    project.title,
    project.summary,
    project.flow.map(([label]) => label).join("|"),
    project.next,
    `${project.progress}% de avance · ${project.status}`,
  )}>
    <div>
      <div class="roadmap-kicker">${escapeHtml(project.kicker)}</div>
      <h2>${escapeHtml(project.title)}</h2>
      <p>${escapeHtml(project.summary)}</p>
      <span class="roadmap-status">${escapeHtml(project.status)}</span>
    </div>
    <div class="progress-ring" aria-label="${project.progress}% de avance">
      <svg viewBox="0 0 120 120" aria-hidden="true">
        <circle class="ring-track" cx="60" cy="60" r="46"></circle>
        <circle class="ring-value" cx="60" cy="60" r="46"
          style="stroke-dasharray:${dash.toFixed(1)} ${circumference.toFixed(1)}"></circle>
      </svg>
      <div><strong>${project.progress}%</strong><small>Avance estimado</small></div>
    </div>
  </section>

  <section class="roadmap-grid focus-group" aria-label="Indicadores del proyecto">
    ${project.metrics.map(renderMetric).join("")}
  </section>

  <section class="roadmap-section" ${helpAttrs(
    `Arquitectura de ${project.title}`,
    "El esquema muestra el recorrido desde la fuente hasta el resultado operativo.",
    project.flow.map(([label]) => label).join("|"),
    `Esta arquitectura soporta el objetivo: ${project.summary}`,
    "Flujo objetivo",
  )}>
    <header>
      <div>
        <h3>Qué se va a construir</h3>
        <p>Flujo funcional desde el dato o evento hasta el resultado para el usuario.</p>
      </div>
    </header>
    <div class="flow-map focus-group" style="--flow-count:${flowColumns}">
      ${project.flow.map(renderFlowNode).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Fases y avance",
    "Cada barra representa el porcentaje estimado con base en los artefactos, pruebas y componentes existentes.",
    "Descubrimiento|Diseño|Construcción|Integración|Validación|Operación",
    `El avance consolidado de ${project.title} es ${project.progress}%.`,
    "Control de avance",
  )}>
    <header>
      <div>
        <h3>Fases y porcentaje de avance</h3>
        <p>Estimación basada en código, documentación, prototipos, pruebas y servicios ya disponibles.</p>
      </div>
    </header>
    <div class="phase-grid focus-group">
      ${project.phases.map(renderPhase).join("")}
    </div>
    <div class="roadmap-note"><b>Siguiente hito:</b> ${escapeHtml(project.next)}</div>
  </section>

  ${extraSection}

  <section class="roadmap-section" ${helpAttrs(
    `Entregables de ${project.title}`,
    "Estos componentes conformarán el portal y su operación futura.",
    "Necesidad|Diseño|Desarrollo|Pruebas|Portal operativo",
    "Cada entregable debe quedar integrado al Portal Corporativo con SSO y seguimiento.",
    "Alcance final",
  )}>
    <header>
      <div>
        <h3>Entregables del portal</h3>
        <p>Componentes que se incorporarán progresivamente hasta completar la claqueta.</p>
      </div>
    </header>
    <div class="deliverable-grid focus-group">
      ${project.deliverables.map(renderDeliverable).join("")}
    </div>
  </section>`;

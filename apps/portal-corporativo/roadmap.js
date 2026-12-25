const ROADMAPS = {
  "server-ia": {
    title: "ServerIA",
    kicker: "GATEWAY MULTI-MODELO, AGENTES Y GOBIERNO DE IA",
    summary:
      "Plataforma corporativa que centraliza modelos locales y externos detrás de aliases controlados, un gateway con cola y auditoría, cinco agentes especializados, herramientas aisladas y consultas DBA de solo lectura.",
    progress: 78,
    status: "Gateway, tres aliases y pipeline de cinco roles operativos · frontera híbrida en piloto",
    metrics: [
      ["Gateway", "v0.2.0", "/api legacy y /v1 OpenAI-compatible con token, cola de 8 y timeout de 300 s"],
      ["Aliases", "3 productivos", "reasoner, local_coder y embedding resuelven modelos locales"],
      ["Agentes", "5 roles", "Analista, Arquitecto, Programador, DBA y QA independiente"],
      ["Evidencia", "14/14 PASS", "Contrato /v1: token, tools, streaming, timeout, cancelación y JSON"],
    ],
    flow: [
      ["Clientes y harness", "Portales LAN, Continue, DeepSeek Harness y agentes internos solicitan un alias."],
      ["Gateway y contratos", "Valida token, alias, tamaño, concurrencia, cola, timeout y correlación."],
      ["Router de modelos", "Dirige cada alias a Ollama local o al proveedor frontera autorizado."],
      ["Modelos locales y externos", "GPT-OSS, Qwen, Nomic y DeepSeek V4 detrás de contratos estables."],
      ["Agentes y ToolBroker", "Roles especializados con herramientas confinadas, scope, presupuesto y auditoría."],
      ["Resultado y evidencia", "Respuesta estructurada, validadores, pruebas, hashes y bitácora JSONL."],
    ],
    phases: [
      ["Gateway y contratos", 95, "Contrato legacy, /v1 con Bearer, límites, cola, timeout y logs JSON."],
      ["Homologación y aliases", 91, "Tres modelos productivos, benchmark y rollback de GPT-OSS."],
      ["ToolBroker y seguridad", 88, "Sandbox bubblewrap, scope de escritura, red bloqueada y auditoría."],
      ["Pipeline de cinco agentes", 84, "Analista → Arquitecto → Programador → DBA → ejecución → QA."],
      ["DBA Odoo read-only", 80, "Odoo 8 y 19 con guard SQL, transacción READ ONLY y rollback."],
      ["Frontera híbrida DeepSeek", 64, "Proxy Anthropic-compatible, streaming, tools y dos modelos autorizados."],
      ["RAG y memoria", 34, "103 documentos relevados; vector store y flujo final parciales."],
      ["Portal de administración", 22, "Catálogo, salud, consumo, agentes, tokens y operación."],
    ],
    deliverables: [
      ["Gateway multi-contrato", "Un único acceso con aliases, cola, límites y trazabilidad."],
      ["Catálogo multi-modelo", "Modelos locales, candidatos evaluados y frontera externa bajo política."],
      ["Pipeline de agentes", "Cinco roles con contratos JSON, validadores y reparación controlada."],
      ["ToolBroker aislado", "Ejecución sin red, sin escape de rutas, con timeout, cuota y auditoría."],
      ["DBA read-only", "Consultas Odoo 8/19 sin escritura y con aprobación humana para cambios."],
      ["Memoria y RAG", "Indexación documental, citas, permisos y contexto presupuestado."],
      ["Observabilidad", "Latencia, cola, errores, tokens, uso, capacidad y costo."],
      ["Portal de gobierno IA", "Modelos, agentes, conectores, políticas, evidencias y aprobaciones."],
    ],
    serverLocalProductive: [
      {
        name: "GPT-OSS 20B",
        provider: "OpenAI open-weight · Ollama",
        model: "gpt-oss:20b",
        alias: "reasoner",
        state: "PRODUCTIVO",
        role: "Analista · Arquitecto · QA",
        detail: "20,9B MXFP4; contexto 131k; tools y thinking. Revisión nueva publicada y smoke test OK; rollback conservado.",
      },
      {
        name: "Qwen3-Coder 30B",
        provider: "Qwen · Ollama",
        model: "qwen3-coder:30b",
        alias: "local_coder",
        state: "PRODUCTIVO",
        role: "Programador · DBA",
        detail: "21/21 tareas en homologación; multifile 100%; p95 72,2 s; RAM peak 19,1 GB; tools habilitados.",
      },
      {
        name: "Nomic Embed Text",
        provider: "Nomic · Ollama",
        model: "nomic-embed-text:latest",
        alias: "embedding",
        state: "PRODUCTIVO",
        role: "Embeddings · RAG",
        detail: "137M parámetros; vector de 768 dimensiones; contexto 2k. Publica embeddings por el gateway.",
      },
    ],
    serverLocalEvaluated: [
      {
        name: "Qwen3-Coder Harness 30B",
        provider: "Qwen · Ollama",
        model: "qwen3-coder-harness:30b",
        state: "RESERVA HOMOLOGADA",
        role: "Respaldo de local_coder",
        detail: "21/21 y multifile 100%; p95 90,6 s; RAM peak 20,4 GB. Rinde menos que Qwen3-Coder directo.",
      },
      {
        name: "Qwen3-Coder Next 80B",
        provider: "Qwen · Ollama",
        model: "qwen3-coder-next-harness:80b",
        state: "NO-GO PRINCIPAL",
        role: "Investigación coder",
        detail: "Multiherramienta PASS, pero coding parcial/FAIL y 5,3 tok/s. Descartado como ejecutor por latencia y RAM.",
      },
      {
        name: "Qwen3.8 27B Harness",
        provider: "Qwen · Ollama",
        model: "qwen3.8-harness:27b",
        state: "NO-GO EN ROLES",
        role: "Investigación business",
        detail: "Business 9/10 y multiherramienta PASS; direct 4/6 y 4,5 tok/s. No cumple latencia ni coding de los roles.",
      },
      {
        name: "GLM-4.7 Flash 30B",
        provider: "Zhipu · Ollama",
        model: "glm-4.7-flash-harness:30b",
        state: "NO-GO AGENTE",
        role: "Investigación",
        detail: "Direct 6/6, pero DSH/multiherramienta FAIL y business 7/10. No apto como agente o coder principal.",
      },
      {
        name: "Nemotron 3.5 Lightning 30B",
        provider: "NVIDIA · Ollama",
        model: "nemotron-3.5-lightning-harness:30b",
        state: "CANDIDATO SUPERVISOR",
        role: "Investigación multiagente",
        detail: "Tools y multiherramienta PASS; business 9/10; 6,0 tok/s. Útil supervisado, NO-GO como principal.",
      },
      {
        name: "Devstral Small 2 24B",
        provider: "Mistral · Ollama",
        model: "devstral-small-2:24b",
        state: "NO-GO CODER",
        role: "Investigación coder",
        detail: "19/21 tareas, multifile 33,3% y p95 87,8 s. No supera el baseline de Qwen3-Coder.",
      },
      {
        name: "DeepSeek-R1 7B",
        provider: "DeepSeek · Ollama",
        model: "deepseek-r1:7b",
        state: "INSTALADO / INVESTIGACIÓN",
        role: "Razonamiento local",
        detail: "7,6B Q4_K_M; thinking y contexto 131k; sin tools y sin alias productivo.",
      },
      {
        name: "Llama 3.2 3B",
        provider: "Meta · Ollama",
        model: "llama3.2:3b",
        state: "INSTALADO / BASE",
        role: "Pruebas livianas",
        detail: "3,2B Q4_K_M con completion y tools; conservado para investigación, sin alias ni pipeline.",
      },
    ],
    serverExternal: [
      {
        name: "DeepSeek V4 Pro 1M",
        provider: "DeepSeek API · proxy Anthropic 127.0.0.1:8082",
        model: "deepseek-v4-pro[1m] → deepseek-v4-pro",
        state: "PILOTO HÍBRIDO",
        role: "Arquitecto / reviewer frontera",
        detail: "Messages, tools, streaming SSE, usage y normalización de modelo validados. No está conectado al pipeline local final.",
      },
      {
        name: "DeepSeek V4 Flash",
        provider: "DeepSeek API · proxy Anthropic 127.0.0.1:8082",
        model: "deepseek-v4-flash",
        state: "PILOTO HÍBRIDO",
        role: "Rol frontera rápido",
        detail: "Modelo permitido explícitamente y validado en precheck híbrido; comparte contrato, auditoría y allowlist del proxy.",
      },
      {
        name: "DeepSeek Chat API",
        provider: "DeepSeek API OpenAI-compatible",
        model: "deepseek-chat",
        state: "CONFIGURADO",
        role: "Integraciones de plataforma",
        detail: "Variable y clave presentes en el entorno de plataforma; no forma parte de los cinco roles locales validados.",
      },
      {
        name: "OpenAI GPT-4o-mini",
        provider: "OpenAI API",
        model: "gpt-4o-mini",
        state: "CONFIGURADO / LEGADO",
        role: "Integración histórica",
        detail: "Credencial y modelo presentes en la plataforma; el servicio de tableros que lo usaba no está activo en el flujo final.",
      },
      {
        name: "Claude Code",
        provider: "Cliente Anthropic Messages",
        model: "deepseek-v4-pro[1m] · deepseek-v4-flash",
        state: "PUENTE EXTERNO",
        role: "Cliente de desarrollo",
        detail: "Claude Code habla con el proxy Anthropic-compatible y éste responde con DeepSeek V4. No hay un modelo Claude de Anthropic desplegado en el core.",
      },
      {
        name: "Gemini 2.5 Flash",
        provider: "Google Gemini API",
        model: "gemini-2.5-flash",
        state: "CONFIGURADO / NO CORE",
        role: "Extensión futura",
        detail: "Clave y modelo presentes en el .env de plataforma; sin integración ni pruebas dentro del pipeline ServerIA validado.",
      },
    ],
    serverAgents: [
      {
        name: "Analista",
        alias: "reasoner",
        output: "Requisitos y riesgos",
        detail: "Convierte el pedido en resumen, requisitos, supuestos, riesgos, preguntas y criterios de aceptación JSON.",
        limit: "Sin acceso a datos productivos",
      },
      {
        name: "Arquitecto",
        alias: "reasoner",
        output: "Diseño verificable",
        detail: "Define componentes mínimos, flujo, interfaces, controles y estrategia de pruebas sin sobrearquitectura.",
        limit: "Proveedor frontera aún no conectado",
      },
      {
        name: "Programador",
        alias: "local_coder",
        output: "Código y tests",
        detail: "Propone archivos Python puros y pruebas dentro de un workspace aislado; no escribe directamente en repositorios.",
        limit: "Solo sandbox",
      },
      {
        name: "DBA",
        alias: "local_coder",
        output: "SQL read-only",
        detail: "Genera SELECT/WITH; el guard confina tablas, aplica dialecto, límite de filas, timeout y rollback obligatorio.",
        limit: "Sin DML, DDL ni escritura real",
      },
      {
        name: "QA independiente",
        alias: "reasoner",
        output: "PASS · FAIL · HOLD",
        detail: "Revisa evidencia, emite severidades P0–P3, pruebas requeridas y límites; puede forzar una reparación y nueva revisión.",
        limit: "Aprobación humana pendiente de integrar",
      },
    ],
    serverEvidence: [
      ["Contrato /v1", "14/14", "Autorización, aliases, tools, streaming, cancelación, timeout y formato JSON.", 100],
      ["ToolBroker", "25/25", "G01–G25 PASS; 0 secretos, 0 fuga de red, 0 path traversal y auditoría 100%.", 100],
      ["Pruebas de roles", "24/24", "Contratos, guard SQL, PostgreSQL read-only, Odoo y aprobación humana.", 100],
      ["Pipeline ejecutado", "PASS", "Cinco roles, cinco tests de código OK, DBA read-only y QA final PASS sin revisiones.", 100],
      ["Proxy frontera", "PASS", "Anthropic Messages, tool use, SSE, usage y allowlist de dos modelos DeepSeek.", 90],
      ["Gateway integrado", "6/6", "Legacy, /v1, concurrencia compartida, token y embedding productivo.", 100],
      ["RAG", "PARCIAL", "103 documentos relevados; vector store y respuesta final todavía no verificados.", 34],
    ],
    next: "Conectar la frontera al pipeline con aprobación humana, cerrar RAG gobernado y construir el portal de modelos, agentes y evidencias.",
  },
  "security-ia": {
    title: "SecurityIA",
    kicker: "AUDITORÍA CORPORATIVA DE SOLO LECTURA · ENTRA ID · GRAPH · EXCHANGE",
    summary:
      "Recolecta evidencia de Entra ID, Microsoft Graph y Exchange Online mediante un cliente de solo lectura, la normaliza y redacta, evalúa 36 reglas contra marcos de referencia y conserva hallazgos, riesgo e historial en PostgreSQL.",
    progress: 64,
    status: "V1.1 desplegada y validada en software · primer piloto Entra bloqueado por autenticación",
    metrics: [
      ["Pruebas", "336", "19 módulos offline; 332/336 pasan en el clon actual y 4 fallan por .env local"],
      ["Reglas", "36", "28 Entra · 4 postura/alertas · 4 Exchange; 3 críticas y 12 altas"],
      ["Permisos", "14 app roles", "20 capacidades y 5 perfiles acumulativos desde piloto hasta completo"],
      ["Piloto real", "En curso", "App y SP existen; 9/9 controles criptográficos; AADSTS700016 abierto"],
    ],
    flow: [
      ["Entra ID · Graph · Exchange", "Identidades, MFA, PIM, Acceso Condicional, aplicaciones, Secure Score, alertas y buzones."],
      ["Conectores solo lectura", "Solo GET/HEAD y un POST de búsqueda en lista blanca; hosts y métodos fallan cerrados."],
      ["Normalización y evidencia", "Modelo común, redacción de secretos, huellas estables y motivo de límites."],
      ["36 reglas y marcos", "CIS, NIST, ISO y Secure Score; severidad dinámica y estados no concluyentes honestos."],
      ["Hallazgos · riesgo · PostgreSQL", "Ciclo de vida, historial, resumen, reporte, CLI y seguimiento operativo."],
    ],
    phases: [
      ["Contrato y conectores", 94, "Graph app-only, certificado, allowlist, solo lectura y diagnóstico."],
      ["Recolección y evidencia", 88, "Servicios Entra/Exchange, normalización, redacción y truncamiento honesto."],
      ["Reglas y marcos", 90, "36 reglas, 5 frameworks, severidad dinámica y no conclusión."],
      ["Hallazgos y riesgo", 86, "Huellas estables, estados, explicabilidad y riesgo normalizado."],
      ["Persistencia PostgreSQL", 78, "Modelo, repositorio, resumen y purga implementados; esquema real por inicializar."],
      ["Suite automatizada", 96, "336 pruebas diseñadas; 332/336 pasan en el clon actual; 4 fallos de contrato .env."],
      ["Piloto real Entra ID", 34, "Objetos y criptografía verificados; autenticación bloqueada por AADSTS700016."],
      ["Exchange Online y monitoreo", 22, "Endpoints beta, rol de lectura, programación, alertas y portal pendientes."],
    ],
    deliverables: [
      ["Inventario de identidades", "Cuentas, privilegios, grupos, aplicaciones y exposición."],
      ["Motor de 36 reglas", "Cumplimiento versionado, evidencia y mapeo CIS/NIST/ISO/Secure Score."],
      ["Perfiles de mínimo privilegio", "Cinco etapas acumulativas entre 3 y 14 app roles."],
      ["Hallazgos auditables", "Criticidad, huella estable, historial, excepciones y ciclo de vida."],
      ["Reportes y CLI", "Diagnóstico, permisos, reglas, auditoría dry-run, resumen y exportación."],
      ["Persistencia PostgreSQL", "Ejecuciones, capacidades, hallazgos, resúmenes y purga."],
      ["Piloto Entra y Exchange", "Autenticación real, recolección completa y primeras conclusiones."],
      ["Portal SecurityIA", "Postura, riesgos, responsables, tendencia y seguimiento."],
    ],
    securityRuleGroups: [
      {
        domain: "Entra ID · identidad, privilegios, acceso y postura",
        count: 28,
        share: 78,
        detail: "Administradores, MFA, PIM, Acceso Condicional, aplicaciones, credenciales, inicios de riesgo, Secure Score y consentimiento.",
      },
      {
        domain: "Postura y alertas de seguridad",
        count: 4,
        share: 11,
        detail: "Alertas altas sin resolver, antigüedad mayor a 30 días, Secure Score y comparación contra promedio.",
      },
      {
        domain: "Exchange Online",
        count: 4,
        share: 11,
        detail: "Alertas de correo, buzones huérfanos, actividad en cuentas deshabilitadas y cobertura todavía limitada.",
      },
    ],
    securitySeverity: [
      ["Críticas", 3, "critical"],
      ["Altas", 12, "high"],
      ["Medias", 13, "medium"],
      ["Bajas", 3, "low"],
      ["Informativas", 5, "info"],
    ],
    securityProfiles: [
      ["Piloto", "3", "4", 44, "Organización, cuentas, actividad resumida e inicios de sesión"],
      ["Identidad", "6", "8", 50, "Agrega grupos, roles, PIM y registro de MFA"],
      ["Políticas", "8", "11", 58, "Acceso Condicional, valores predeterminados y autorización"],
      ["Aplicaciones", "9", "13", 66, "Aplicaciones, credenciales y principales de servicio"],
      ["Completo", "14", "20", 100, "Consentimientos, Secure Score, alertas y Exchange Online beta"],
    ],
    securityTests: [
      {
        label: "Suite total diseñada",
        value: "336",
        detail: "19 módulos; Graph simulado con MockTransport, SQLite en memoria y sin credenciales reales.",
      },
      {
        label: "Ejecución en clon actual",
        value: "332 / 336",
        detail: "4 fallos exclusivamente del contrato .env: archivo local mezclado de 759 líneas frente a plantilla de 163.",
      },
      {
        label: "Cobertura de reglas",
        value: "52 tests",
        detail: "Cumplimiento, severidad, perfiles, evidencia, hallazgos y comportamiento no concluyente.",
      },
      {
        label: "Graph y autenticación",
        value: "41 tests",
        detail: "26 pruebas del cliente Graph y 15 de autenticación app-only con certificado.",
      },
    ],
    securityPilot: [
      ["Aplicación y service principal", "OK", "Objetos Entra existen, Application ID coincide y el principal está habilitado para inicio de sesión.", true],
      ["Controles criptográficos", "9 / 9", "Certificado, llave, x5t, hash del entorno, código instalado y reloj coinciden.", true],
      ["Garantía de solo lectura", "OK", "Cliente bloquea escrituras; única excepción POST whitelisted de búsqueda; sin cambios de estado.", true],
      ["Esquema PostgreSQL", "PENDIENTE", "El esquema existe en código; falta ejecutar db init en el despliegue real.", false],
      ["Autenticación real Entra", "BLOQUEADO", "AADSTS700016: no se obtuvo token; todavía no hubo lectura real en Graph.", false],
      ["Piloto Exchange Online", "PENDIENTE", "Requiere rol de lectura, endpoints beta y perfil de permisos ampliado.", false],
    ],
    next: "Resolver huella y consentimiento del piloto Entra, limpiar el .env local, inicializar PostgreSQL y ejecutar la primera auditoría real.",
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
  "transformacion-digital": {
    title: "Accesos Digitales",
    kicker: "PROGRAMA DE TRANSFORMACIÓN DIGITAL END-TO-END",
    summary:
      "Programa transversal que nace del plan híbrido SYSPRO + Odoo y evoluciona hacia portales, datos, IA, controles y auditoría. Su objetivo es ordenar procesos en todas las áreas durante los próximos doce meses y demostrar valor con evidencia.",
    progress: 34,
    status: "Programa en consolidación · aplicaciones operativas y once iniciativas en construcción",
    metrics: [
      ["Portafolio", "12 + 11", "Doce portales operando y once iniciativas en construcción"],
      ["Alcance", "Todas las áreas", "Comercial, compras, producción, calidad, finanzas, RRHH, documentos, respaldos y administración"],
      ["Gobierno", "En consolidación", "Dueños de proceso y dato, controles internos, auditoría y valor"],
      ["Horizonte", "12 meses", "Plan trimestral por área: ordenar, construir, controlar y consolidar"],
    ],
    flow: [
      ["Antecedentes y estrategia", "Plan 2024 SYSPRO + Odoo, evolución a portales, datos, IA y agentes."],
      ["Procesos y dueños", "Mapa end-to-end, responsables, reglas, entradas, salidas y puntos de control."],
      ["Datos y arquitectura", "Fuente maestra, DW/ODS, integración, SYSPRO 6–7–8, Odoo y seguridad."],
      ["Portales e IA", "Autoservicio, SSO, administración, asistentes, sensores y automatización controlada."],
      ["Controles y auditoría", "RBAC, segregación, evidencias, SecurityIA, DevEngine, respaldos y revisión."],
      ["Adopción y valor", "Capacitación, KPI, beneficios, reuniones de seguimiento y mejora continua."],
    ],
    phases: [
      ["Gobierno y estrategia", 45, "Sponsor, dueños de proceso, RACI, comité y prioridades."],
      ["Procesos end-to-end", 48, "Mapa único, reglas, controles, reuniones y cierre de brechas."],
      ["Datos e integración", 72, "Maestro/espejo, SYSPRO/Odoo, DW, APIs, réplica y migración."],
      ["Aplicaciones y portales", 85, "Doce portales operativos, SSO, administración y autoservicio."],
      ["Controles y auditoría", 58, "Matriz de controles, evidencias, recertificación, SecurityIA y QA."],
      ["IA y automatización", 68, "ServerIA, agentes, alertas, escenarios, sensores e Industria 4.0."],
      ["Adopción y valor", 40, "Capacitación por rol, KPI, beneficios y gestión del cambio."],
    ],
    deliverables: [
      ["Mapa de procesos", "End-to-end por área, dueño, reglas, riesgos y controles."],
      ["Modelo de gobierno", "Sponsor, comité, PMO, dueños de proceso, datos, seguridad y auditoría."],
      ["Plan anual de procesos", "Hoja de ruta de doce meses por área y trimestre."],
      ["Matriz de controles", "Autorización, trazabilidad, evidencia, continuidad y auditoría."],
      ["Arquitectura digital", "SYSPRO 6–7–8, Odoo, portales, datos, IA y migración."],
      ["Programa Industria 4.0", "Piloto de sensores, integrador, conectividad, datos y escala."],
      ["Modelo de inversión", "IA/datos, automatización/sensores, capacitación y gobierno por etapas."],
      ["Tablero de valor", "OEE, OTIF, scrap, DSO, caja, adopción, riesgo y auditoría."],
    ],
    next: "Aprobar gobierno, dueños, política de IA/datos y plan anual; ejecutar los primeros 90 días con pilotos y auditoría.",
  },
  "pnc-calidad": {
    title: "PNC y Calidad en Planta",
    kicker: "INSPECCIÓN, PRODUCTO NO CONFORME Y ACCIÓN CORRECTIVA",
    summary:
      "Digitaliza la inspección en piso, registra y contiene producto no conforme, define disposición, responsables y acciones correctivas, y cierra cada caso con evidencia y aprendizaje.",
    progress: 46,
    status: "Modelo de inspección y PNC definido · captura en planta por construir",
    metrics: [
      ["Alcance", "Inspección + PNC", "Recepción, proceso, liberación y hallazgos"],
      ["Ciclo PNC", "Abierto → cierre", "Contención, disposición, acción y verificación"],
      ["Evidencia", "Lote + foto + causa", "Trazabilidad desde la orden y el defecto"],
      ["Indicadores", "FPY · PPM", "Recurrencia, retrabajo, rechazo y tiempo de cierre"],
    ],
    flow: [
      ["Orden y lote", "Origen SYSPRO, producto, especificación, turno, máquina y responsable."],
      ["Inspección en planta", "Checklist, muestra, variable, atributo, fotografía y resultado."],
      ["PNC y disposición", "Contención, segregación, reclasificación, retrabajo, uso condicional o rechazo."],
      ["Acción y responsables", "Causa probable, acción inmediata, acción correctiva y fecha compromiso."],
      ["Cierre y aprendizaje", "Verificación de eficacia, tendencia, recurrencia, PPM y lecciones."],
    ],
    phases: [
      ["Proceso y formatos", 72, "Inspecciones, criterios, defectos y disposiciones."],
      ["Relación con SYSPRO", 60, "Orden, operación, lote, producto, máquina y turno."],
      ["Captura móvil en piso", 50, "Checklist, evidencia, etiqueta y operación simple."],
      ["Flujo PNC y disposición", 44, "Estados, aprobadores, plazos y segregación."],
      ["Acción correctiva y cierre", 35, "Causa, responsable, eficacia y recurrencia."],
      ["Tablero y alertas", 28, "FPY, PPM, PNC abiertos, vencidos y tendencia."],
    ],
    deliverables: [
      ["Plantillas de inspección", "Criterios por producto, proceso y punto de control."],
      ["Registro PNC", "Cantidad, lote, defecto, evidencia, contención y disposición."],
      ["Flujo de aprobación", "Calidad, Producción, Bodega y responsables por disposición."],
      ["Acciones correctivas", "Causa, plan, responsable, vencimiento y verificación."],
      ["Trazabilidad y etiquetas", "Identificación de material contenido, retrabajo o rechazo."],
      ["Tablero de calidad", "FPY, PPM, retrabajo, recurrencia y tiempo de cierre."],
    ],
    next: "Validar catálogo de defectos y disposiciones con Calidad antes de llevar la captura a planta.",
  },
  "control-produccion": {
    title: "Control de Producción",
    kicker: "INFORME DEL OPERADOR, SYSPRO Y MOVIMIENTOS DE BODEGA",
    summary:
      "Recibe el reporte del operador en piso, valida cantidades, tiempos, paros, consumo y rechazo, registra el avance en SYSPRO y ejecuta transferencias controladas entre bodegas con trazabilidad completa.",
    progress: 41,
    status: "Flujo operativo definido · integración transaccional y transferencias por construir",
    metrics: [
      ["Captura", "Operador", "Estación o terminal simple por orden y operación"],
      ["Destino", "SYSPRO", "Avance, consumo, terminados, scrap y trazabilidad"],
      ["Movimiento", "Entre bodegas", "Materia prima, WIP, producto terminado, PNC y reversos"],
      ["Control", "Idempotente", "Reintentos seguros, auditoría y reconciliación"],
    ],
    flow: [
      ["Orden y operación", "El operador selecciona OP, operación, máquina, turno y lote."],
      ["Informe de piso", "Cantidad buena, rechazo, tiempo, paro, consumo y evidencia."],
      ["Validación", "Secuencia, saldos, unidad, duplicados, permisos y reglas del producto."],
      ["Registro SYSPRO", "Confirma avance, consumo, producto terminado y scrap mediante integración."],
      ["Transferencias", "Mueve material entre bodegas y registra origen, destino, lote, cantidad y bitácora."],
    ],
    phases: [
      ["Modelo de operación", 68, "Eventos, cantidades, tiempos, paros, scrap y reglas."],
      ["Experiencia del operador", 55, "Búsqueda de OP, teclado táctil, validaciones y confirmación."],
      ["Contrato con SYSPRO", 42, "Comandos, servicios, usuarios, compañía y respuestas."],
      ["Transferencias entre bodegas", 36, "Origen, destino, disponibilidad, lotes y autorización."],
      ["Resiliencia y conciliación", 30, "Cola, idempotencia, reintentos, reversos y alertas."],
      ["Portal de control", 22, "Avance, excepciones, auditoría y desempeño."],
    ],
    controlLoop: [
      {
        step: "01",
        title: "Captura del operador",
        state: "Diseñado",
        value: 74,
        detail: "Orden, operación, máquina, turno, cantidad buena, rechazo, tiempo y paro.",
      },
      {
        step: "02",
        title: "Validación de negocio",
        state: "En modelo",
        value: 58,
        detail: "Secuencia, saldos, unidades, duplicados, permisos y tolerancias.",
      },
      {
        step: "03",
        title: "Registro en SYSPRO",
        state: "Por integrar",
        value: 44,
        detail: "Confirma avance, consumo, terminados y scrap y conserva la respuesta del ERP.",
      },
      {
        step: "04",
        title: "Transferencia y bitácora",
        state: "Por construir",
        value: 34,
        detail: "Mueve material entre bodegas solo después de validar y registrar la evidencia.",
      },
    ],
    transfers: [
      ["Materia prima", "WIP / OP", "Consumo informado por operación", "Definido", 58],
      ["WIP", "Producto terminado", "Ingreso de cantidad buena confirmada", "Diseñado", 46],
      ["WIP", "PNC / Scrap", "Segregación de rechazo o material contenido", "Diseñado", 40],
      ["Producto terminado", "Bodega destino", "Disponibilidad para despacho", "Modelado", 34],
      ["Bodega destino", "Bodega origen", "Devolución o reverso con autorización", "Regla pendiente", 28],
    ],
    deliverables: [
      ["Terminal del operador", "Captura guiada por OP, operación, turno y estación."],
      ["Servicio de informes", "Contrato validado, idempotente y con evidencia de cada envío."],
      ["Integración SYSPRO", "Avance, consumo, terminados, scrap y respuesta del ERP."],
      ["Motor de transferencias", "Movimientos entre bodegas, lotes, cantidades y responsables."],
      ["Conciliación y reversos", "Reintentos, diferencias, autorización y recuperación."],
      ["Portal de control", "Estado por OP, excepciones, auditoría y desempeño operativo."],
    ],
    next: "Definir con SYSPRO los comandos o servicios exactos y validar el primer circuito operador → ERP → bodega.",
  },
  "planificacion-produccion": {
    title: "Planificación y Control de Producción",
    kicker: "PLAN SEMANAL, APROBACIÓN, EJECUCIÓN Y CUMPLIMIENTO",
    summary:
      "Convierte pedidos, capacidad, materiales y restricciones en un plan semanal aprobado y versionado; sigue el avance real contra el plan, alerta atrasos y desfases, controla reemplazos y evalúa el cumplimiento semanal.",
    progress: 38,
    status: "Flujo semanal modelado · reglas de capacidad, alertas y cierre por definir",
    metrics: [
      ["Horizonte", "Semanal", "Pedidos, fechas comprometidas y prioridades"],
      ["Entrada", "Demanda + capacidad", "Materiales, máquinas, turnos, horas y restricciones"],
      ["Control", "Plan aprobado vs. real", "Avance, atrasos, desfases y reemplazos"],
      ["Cierre", "Cumplimiento + causas", "Desempeño por línea, turno, orden y responsable"],
    ],
    flow: [
      ["Pedidos y demanda", "Órdenes, fechas, prioridad, BOM, stock, semifuturo y compromisos."],
      ["Capacidad y restricciones", "Máquinas, turnos, herramientas, materiales, horas y cuellos de botella."],
      ["Propuesta semanal", "Secuencia, fechas, responsables, carga y alertas tempranas."],
      ["Aprobación", "Revisión, ajuste, congelamiento, versión y comunicación del plan."],
      ["Seguimiento y reemplazos", "Real contra plan, atrasos, desfases, impacto, alertas y cambios aprobados."],
      ["Cierre y desempeño", "Cumplimiento, causas, adherencia, OTIF, reprogramaciones y aprendizaje."],
    ],
    phases: [
      ["Fuentes de pedidos", 60, "Órdenes, fechas, prioridades, BOM, stock y compromisos."],
      ["Capacidad y restricciones", 48, "Líneas, máquinas, turnos, herramientas y materiales."],
      ["Plan y aprobación", 42, "Propuesta, revisión, congelamiento, versión y responsables."],
      ["Seguimiento diario", 34, "Avance por OP, operación, línea y fecha comprometida."],
      ["Alertas y reemplazos", 30, "Atrasos, desfases, impacto, propuesta y autorización."],
      ["Cierre y desempeño", 24, "Cumplimiento, adherencia, OTIF, causas y comparativo."],
    ],
    weekLifecycle: [
      ["Planificar", "Pedidos + capacidad", "Propuesta", 60, "Consolida demanda, materiales, horas y restricciones."],
      ["Aprobar", "Revisión y ajuste", "Control", 48, "Congela alcance, secuencia, fechas y responsable."],
      ["Publicar", "Versión oficial", "Control", 44, "Distribuye el plan aprobado y registra cambios."],
      ["Seguir", "Plan vs. real", "Ejecución", 38, "Mide avance por orden, operación, línea y turno."],
      ["Alertar", "Atraso o desfase", "Control", 34, "Detecta riesgo de fecha, secuencia o capacidad."],
      ["Reemplazar", "Cambio aprobado", "Excepción", 30, "Registra reemplazo, motivo, impacto y autorización."],
      ["Cerrar", "Cumplimiento", "Evaluación", 24, "Calcula resultado semanal y causas de desvío."],
    ],
    weeklyMetrics: [
      ["Cumplimiento semanal", "Órdenes terminadas a tiempo / plan aprobado", "Por construir", 34],
      ["Adherencia al plan", "Secuencia y fechas ejecutadas versus versión aprobada", "Por construir", 30],
      ["OTIF de producción", "Cantidad completa y a tiempo por pedido u orden", "Por construir", 28],
      ["Atrasos y desfases", "Días, órdenes, operaciones, líneas y causa raíz", "Regla pendiente", 32],
      ["Reemplazos y reprogramaciones", "Cantidad, motivo, impacto, aprobador y recuperación", "Regla pendiente", 30],
      ["Desempeño por línea y turno", "Cumplimiento, productividad, paros, calidad y variación", "Por construir", 26],
    ],
    deliverables: [
      ["Bandeja de demanda", "Pedidos, prioridad, fecha comprometida y restricciones."],
      ["Modelo de capacidad", "Líneas, máquinas, turnos, herramientas y horas disponibles."],
      ["Plan semanal versionado", "Secuencia, fechas, carga, escenarios y congelamiento."],
      ["Flujo de aprobación", "Comité, observaciones, responsables, firma y comunicación."],
      ["Torre de seguimiento", "Avance real, atrasos, desfases, alertas y reemplazos."],
      ["Cierre y desempeño", "Cumplimiento, adherencia, OTIF, causas y comparativos."],
    ],
    next: "Acordar prioridades, capacidad, tolerancias de alerta y reglas de reemplazo para un piloto semanal.",
  },
  "programacion-multiagente": {
    title: "DevEngine · Programación Multiagente",
    kicker: "MOTOR AUTÓNOMO DE DESARROLLO MULTIAGENTE",
    summary:
      "DevEngine transforma un requerimiento en lenguaje natural en software: estructura el alcance, bloquea entradas ambiguas, planifica, genera archivos, valida seguridad y arquitectura, ejecuta pruebas, puntúa con QA, decide con Manager y aprende entre iteraciones.",
    progress: 86,
    status: "Pipeline completo y autooptimización activa · 111 de 112 pruebas aprobadas",
    metrics: [
      ["Pipeline", "10 etapas", "Intake → Pre-Flight → Codex → Cline → Guardrails → Workspace → Test Runner → Architecture Validator → QA → Manager"],
      ["Agentes", "4 + orquestador", "Codex analista, Cline generador, QA validador y Manager; DevOrchestrator coordina el loop"],
      ["Autooptimización", "Activa", "Memoria, métricas, incremental, umbrales adaptativos, routing, prompts, templates y assertions"],
      ["Pruebas", "111 / 112", "Suite completa aprobada salvo una validación documental por un token heredado"],
    ],
    flow: [
      ["Requerimiento y contexto", "Entrada por carpeta, archivo o CLI con documentos, imágenes, restricciones, datos y aceptación."],
      ["Intake y Pre-Flight", "Normaliza a JSON, conserva raw_text, diagnostica completitud y detiene solicitudes ambiguas o bloqueadas."],
      ["Codex y Cline", "Codex produce plan, instrucciones y estructura; Cline genera archivos desde el plan y la memoria relevante."],
      ["Guardrails y Workspace", "Bloquean secretos y rutas no autorizadas; sólo persisten dentro de workspace/generated_code/."],
      ["Pruebas y arquitectura", "Test Runner ejecuta sintaxis, pruebas y assertions; Architecture Validator verifica estructura y dependencias."],
      ["QA, Manager y aprendizaje", "QA asigna score y feedback; Manager decide continuar o detener y el motor guarda evidencia y aprende."],
    ],
    phases: [
      ["Intake y Pre-Flight", 92, "Normalización JSON, conservación de raw_text, diagnóstico y bloqueo temprano."],
      ["Codex y Cline", 90, "Análisis, plan, generación por arquetipo, contexto perezoso y evolución incremental."],
      ["Guardrails y Workspace", 90, "Límite de escritura, bloqueo de secretos, persistencia segura y poda de artefactos."],
      ["Test Runner", 88, "Sintaxis, pruebas técnicas, requirements_test.py, auditoría de dependencias y perfilado."],
      ["Architecture Validator", 88, "Estructura vs manifiesto, entrypoints, capas, dependencias prohibidas y evidencias."],
      ["QA y scoring", 90, "Cinco dimensiones, deduplicación AST, complejidad, cobertura semántica, Gemini review y regresiones."],
      ["Manager y autooptimización", 90, "Continue/stop, mejor resultado, memoria causal, umbrales, prompts, templates y snippets."],
      ["Dashboard, empaquetado y CI", 76, "Dashboard/monitor, progreso en vivo, PyInstaller, limpieza de locks y workflow de pruebas."],
    ],
    deliverables: [
      ["CLI autónomo", "run_dev.py con dry-run, dashboard, resume, selección de rutas y empaquetado."],
      ["Pipeline de 10 etapas", "Intake, Pre-Flight, Codex, Cline, Guardrails, Workspace, Test Runner, Architecture Validator, QA y Manager."],
      ["Contratos JSON", "Diez esquemas versionados para análisis, paquete generado, validación, decisión y etapas."],
      ["Agentes y proveedores", "OpenAI/Codex, DeepSeek/Cline-QA y Gemini/Manager mediante proveedores OpenAI-compatible."],
      ["Motor de autooptimización", "ProjectMemory, métricas, incremental, routing, calibración, prompts, snippets y evolución de templates."],
      ["8 arquetipos", "CLI, API web, fullstack, escritorio, móvil, librería, extensión y pipeline de datos."],
      ["Dashboard y monitor", "Progreso por etapa, diagnóstico Pre-Flight, estado API y observación en vivo."],
      ["Empaquetado y trazabilidad", "Logs por corrida, métricas, requirements_test.py, mejor resultado, limpieza y construcción PyInstaller."],
    ],
    multiagentComponents: [
      ["DevOrchestrator", "Coordina el loop, invoca agentes, conserva mejor resultado, persiste artefactos y gestiona iteraciones.", 92],
      ["Intake + Pre-Flight", "Normaliza lenguaje natural, conserva raw_text, diagnostica riesgos y bloquea entradas no accionables.", 92],
      ["Codex · AnalystAgent", "Interpreta contexto, reutiliza memoria y entrega plan, instrucciones y estructura de archivos.", 90],
      ["Cline · CoderAgent", "Genera archivos por arquetipo, inyecta skills/snippets y evoluciona código en iteraciones posteriores.", 90],
      ["Guardrails + Workspace", "Protege rutas y secretos, valida seguridad y escribe sólo en workspace/generated_code/.", 90],
      ["Test Runner", "Ejecuta compilación, pruebas técnicas, requirements_test.py y perfiles de rendimiento.", 88],
      ["Architecture Validator", "Verifica estructura, entrypoint, capas, manifiestos, ciclos y reglas de dependencia.", 88],
      ["QA · ValidatorAgent", "Puntúa funcionalidad, técnica, cobertura, regresiones y coherencia con feedback accionable.", 90],
      ["Manager + Autooptimización", "Decide continue/stop/redo, conserva mejor resultado y alimenta memoria, prompts y templates.", 90],
      ["Dashboard + Monitor", "Expone progreso, etapas, diagnóstico, métricas y estado del loop en interfaz web/escritorio.", 84],
    ],
    multiagentRoles: [
      ["Intake", "JSON estructurado + raw_text", "Detecta bases, tablas, imágenes, documentos, integraciones, restricciones y aceptación."],
      ["Pre-Flight", "Diagnóstico y bloqueo", "Emite actionability, riesgos predictivos, preguntas y detiene el flujo antes de gastar generación."],
      ["Codex", "Plan e instrucciones", "Analiza el requerimiento y evoluciona el plan previo con memoria y feedback de QA."],
      ["Cline", "Paquete de archivos", "Materializa código, especificaciones y recursos; conserva scaffold válido entre iteraciones."],
      ["Guardrails", "Hallazgos de seguridad", "Impide rutas fuera del workspace, archivos .env y escritura insegura."],
      ["Workspace", "Persistencia controlada", "Aplica escritura aprobada, poda artefactos obsoletos y registra archivos generados."],
      ["Test Runner", "Evidencia técnica", "Compila, ejecuta pruebas y assertions funcionales, audita dependencias y mide rendimiento."],
      ["Architecture Validator", "Resultado estructural", "Valida capas, manifiesto, entry point, imports y reglas de arquitectura."],
      ["QA", "Score y feedback", "Cruce de cobertura, deduplicación, complejidad, regresiones, Gemini review y assertions."],
      ["Manager", "Continue / stop / redo", "Decide con score, riesgo, stagnation, entropy trap y delta de mejora; conserva el mejor resultado."],
    ],
    multiagentStates: [
      "INTAKE", "PRE-FLIGHT", "CODEX", "CLINE", "GUARDRAILS",
      "WORKSPACE", "TEST RUNNER", "ARCHITECTURE", "QA", "MANAGER",
    ],
    multiagentProviders: [
      ["01", "Codex · OpenAI", "Analista y planificador", "Configuración actual con gpt-4.1/gpt-4o-mini. Interpreta el requerimiento y produce el plan que consume Cline."],
      ["02", "Cline + QA · DeepSeek", "Generación y validación", "Configuración actual con deepseek-v4-pro. Cline genera archivos y QA evalúa score, cobertura, regresiones y hallazgos."],
      ["03", "Manager · Gemini", "Control y decisión", "Configuración actual con gemini-2.5-flash. Decide continuar, detener o rehacer y conserva la mejor iteración."],
    ],
    multiagentGates: [
      ["Pre-Flight", "Bloquea requisitos vacíos, ambiguos, inconsistentes o inalcanzables."],
      ["Guardrails", "Controla rutas, secretos y escritura segura antes de persistir."],
      ["Test Runner", "Sintaxis, tests, requirements_test.py, dependencias y rendimiento."],
      ["Architecture Validator", "Estructura real, entrypoint, capas, manifiesto y dependencias."],
      ["QA scoring", "Cinco dimensiones, cobertura semántica, regresiones y review Gemini."],
      ["Manager policy", "Score objetivo, límite de iteraciones, mejor resultado y señales de estancamiento."],
    ],
    multiagentControls: [
      {
        title: "Límite de escritura y trazabilidad",
        state: "Activo",
        detail: "DevEngine sólo escribe en workspace/generated_code/; bloquea .env y conserva raw_text, logs, manifiestos, métricas y artefactos por corrida.",
      },
      {
        title: "Política de iteraciones",
        state: "Configurada",
        detail: "Máximo tres iteraciones por defecto, score objetivo 90 configurable, conservar el mejor resultado y detener tras dos intentos sin mejora.",
      },
      {
        title: "Autooptimización activa",
        state: "Implementada",
        detail: "Memoria entre corridas, calibración de scoring, routing por complejidad, optimización de prompts, snippets, templates y assertions dinámicas.",
      },
    ],
    multiagentImplemented: [
      "Pipeline completo de 10 etapas y diez contratos JSON versionados.",
      "Cuatro agentes configurados (Codex, Cline, QA, Manager) y orquestador Python.",
      "Ocho arquetipos de proyecto con plantillas versionadas y validadores estructurales.",
      "Autooptimización: memoria, métricas, incremental, calibración, routing, prompts, snippets y template evolution.",
      "Dashboard web, monitor de progreso, empaquetado PyInstaller y suite de 112 pruebas.",
    ],
    multiagentPending: [
      "Corregir el token legado LEERDIRECTORIOS en SKILL_Feedback.md que deja la suite en 111/112.",
      "Reconstruir el python.exe faltante del entorno virtual o estandarizar su provisión.",
      "Elevar de forma sostenida la calidad del software generado por encima del score objetivo.",
      "Consolidar empaquetado, CI y despliegue reproducible fuera del equipo de desarrollo.",
      "Mantener documentación, skills, templates y pipeline sin deriva entre versiones.",
    ],
    next: "Eliminar el token legado que bloquea la prueba documental, reparar el entorno virtual y cerrar la suite en 112/112 antes de consolidar el despliegue.",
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
document.getElementById("roadmapSubtitle").textContent =
  `Alcance, arquitectura, pruebas y brechas de ${project.title}.`;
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

const renderProductionControl = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Ciclo del informe del operador",
    "El portal captura el reporte en piso, valida las reglas de negocio, registra el avance en SYSPRO y confirma el movimiento de inventario.",
    "Operador|Validación|SYSPRO|Transferencia|Bitácora",
    "Cada informe deja una cadena auditable desde la estación hasta la bodega.",
    "Automatización operativa",
  )}>
    <header>
      <div>
        <h3>Del informe del operador a SYSPRO</h3>
        <p>Lo que ocurre desde que el operador reporta hasta que el movimiento queda confirmado y auditable.</p>
      </div>
    </header>
    <div class="production-loop focus-group">
      ${project.controlLoop.map((item) => `
        <article class="loop-card focusable-block"
          ${helpAttrs(
            item.title,
            item.detail,
            "Dato del operador|Regla de validación|Respuesta SYSPRO|Transferencia de bodega|Evidencia y auditoría",
            `${item.title}: ${item.detail}`,
            `${item.state} · ${item.value}% de definición`,
          )}>
          <div class="loop-head">
            <span class="loop-step">${escapeHtml(item.step)}</span>
            <b>${escapeHtml(item.state)}</b>
          </div>
          <h4>${escapeHtml(item.title)}</h4>
          <p>${escapeHtml(item.detail)}</p>
          <div class="loop-track"><i style="width:${item.value}%"></i></div>
          <small>${item.value}% de definición operativa</small>
        </article>`).join("")}
    </div>
  </section>
  <section class="roadmap-section" ${helpAttrs(
    "Transferencias entre bodegas",
    "El portal solo moverá material cuando exista orden, lote, cantidad, disponibilidad, autorización y respuesta confirmada del ERP.",
    "Bodega origen|Validar saldo y lote|Generar movimiento|Confirmar SYSPRO|Bitácora y conciliación",
    "Mantener inventario y costo confiables, con reversos y responsables identificables.",
    "Alcance funcional de transferencias",
  )}>
    <header>
      <div>
        <h3>Transferencias entre bodegas que controlará el portal</h3>
        <p>Cada movimiento tendrá origen, destino, orden, lote, cantidad, responsable, estado y evidencia de conciliación.</p>
      </div>
    </header>
    <div class="transfer-grid focus-group">
      ${project.transfers.map(([from, to, trigger, status, value]) => `
        <article class="transfer-card focusable-block"
          ${helpAttrs(
            `${from} hacia ${to}`,
            trigger,
            "Inventario disponible|Orden y operación|Validar lote y cantidad|Mover en SYSPRO|Confirmar y registrar",
            `Transferencia ${from} → ${to}: ${trigger}.`,
            `${status} · ${value}% de definición`,
          )}>
          <div class="transfer-route">
            <span>${escapeHtml(from)}</span>
            <b>→</b>
            <span>${escapeHtml(to)}</span>
          </div>
          <p>${escapeHtml(trigger)}</p>
          <div class="transfer-foot">
            <small>${escapeHtml(status)}</small>
            <strong>${value}% definición</strong>
          </div>
          <div class="transfer-track"><i style="width:${value}%"></i></div>
        </article>`).join("")}
    </div>
  </section>`;

const renderProductionPlanning = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Ciclo semanal del plan de producción",
    "El plan nace de pedidos y capacidad, se aprueba y publica, se controla durante la semana, registra reemplazos y termina con una evaluación de cumplimiento.",
    "Pedidos|Capacidad|Aprobación|Seguimiento|Alerta|Reemplazo|Cierre",
    "Mantener una versión oficial del plan y explicar cada desviación durante la semana.",
    "Control semanal",
  )}>
    <header>
      <div>
        <h3>Ciclo semanal: planificar, controlar y cerrar</h3>
        <p>La barra inferior representa el nivel de definición funcional actual de cada etapa, no el cumplimiento de producción.</p>
      </div>
    </header>
    <div class="week-cycle focus-group">
      ${project.weekLifecycle.map(([title, label, area, value, detail], index) => `
        <article class="cycle-card focusable-block"
          ${helpAttrs(
            title,
            detail,
            "Pedidos y capacidad|Propuesta semanal|Aprobación y versión|Seguimiento diario|Alerta y reemplazo|Cierre semanal",
            `${title}: ${detail}`,
            `${area} · ${value}% de definición`,
          )}>
          <div class="cycle-head">
            <span>${String(index + 1).padStart(2, "0")}</span>
            <b>${escapeHtml(area)}</b>
          </div>
          <strong>${escapeHtml(title)}</strong>
          <small>${escapeHtml(label)}</small>
          <p>${escapeHtml(detail)}</p>
          <div class="cycle-track"><i style="width:${value}%"></i></div>
          <em>${value}% definición</em>
        </article>`).join("")}
    </div>
  </section>
  <section class="roadmap-section" ${helpAttrs(
    "Evaluación del desempeño semanal",
    "Al cerrar la semana se compara el plan aprobado con lo ejecutado y se explican atrasos, reemplazos, incumplimientos y causas.",
    "Plan aprobado|Ejecución real|Desviaciones|Causas|Cumplimiento|Desempeño",
    "Evaluar líneas, turnos, responsables y causas para mejorar el plan siguiente.",
    "Indicadores de cierre por definir",
  )}>
    <header>
      <div>
        <h3>Evaluación de desempeño al cierre de la semana</h3>
        <p>Indicadores previstos para comparar el plan aprobado contra el resultado real y explicar sus causas.</p>
      </div>
    </header>
    <div class="weekly-measures focus-group">
      ${project.weeklyMetrics.map(([title, formula, status, value]) => `
        <article class="measure-card focusable-block"
          ${helpAttrs(
            title,
            formula,
            "Plan aprobado|Dato real|Calcular diferencia|Clasificar causa|Responsable y acción",
            `${title}: ${formula}.`,
            `${status} · ${value}% de definición`,
          )}>
          <div class="measure-head">
            <strong>${escapeHtml(title)}</strong>
            <span>${escapeHtml(status)}</span>
          </div>
          <p>${escapeHtml(formula)}</p>
          <div class="measure-track"><i style="width:${value}%"></i></div>
          <small>${value}% de definición funcional</small>
        </article>`).join("")}
    </div>
  </section>`;

const renderServerModelCard = (item, tone) => `
  <article class="model-card is-${tone} focusable-block"
    ${helpAttrs(
      item.name,
      item.detail,
      "Solicitud|Alias y política|Modelo o proveedor|Función autorizada|Evidencia y límites",
      `${item.name}: ${item.role}. ${item.detail}`,
      `${item.state} · ${item.provider}`,
    )}>
    <div class="model-card-head">
      <span class="model-state">${escapeHtml(item.state)}</span>
      <small>${escapeHtml(item.provider)}</small>
    </div>
    <h4>${escapeHtml(item.name)}</h4>
    <code>${escapeHtml(item.model)}</code>
    ${item.alias ? `<span class="model-alias">alias · ${escapeHtml(item.alias)}</span>` : ""}
    <p class="model-role">${escapeHtml(item.role)}</p>
    <p>${escapeHtml(item.detail)}</p>
  </article>`;

const renderServerIADetail = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Modelos locales productivos",
    "Solo tres modelos están publicados mediante aliases productivos; el cliente no conoce ni puede solicitar el nombre físico.",
    "Cliente|Alias autorizado|Gateway|Ollama local|Respuesta y métricas",
    "Entregar razonamiento, programación y embeddings con modelos homologados y trazables.",
    "3 aliases productivos · gateway v0.2.0",
  )}>
    <header>
      <div>
        <h3>Modelos locales productivos y aliases</h3>
        <p>El catálogo estable oculta el nombre físico y permite cambiar de modelo sin modificar los clientes.</p>
      </div>
    </header>
    <div class="model-grid focus-group">
      ${project.serverLocalProductive.map((item) => renderServerModelCard(item, "production")).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Investigación y homologación de modelos",
    "Se instalaron y probaron múltiples familias con benchmarks de herramienta, código, negocio, latencia y memoria; solo los aprobados se publican.",
    "Candidato local|Benchmark común|Pruebas de rol|Medición de recursos|GO / NO-GO / reserva",
    "Evitar modelos vistosos pero lentos o inestables en los roles que realmente necesita la corporación.",
    "8 modelos clave investigados · 15 artefactos en Ollama",
  )}>
    <header>
      <div>
        <h3>Investigación y homologación: modelos locales evaluados</h3>
        <p>Resultados documentados de la batería común, homologación de coder y pruebas multiherramienta.</p>
      </div>
    </header>
    <div class="model-grid focus-group">
      ${project.serverLocalEvaluated.map((item) => renderServerModelCard(item, "research")).join("")}
    </div>
    <div class="info-strip">
      <b>Lectura para el evaluador:</b> Ollama conserva 15 artefactos contando modelos base, variantes harness y una revisión de rollback de GPT-OSS. No todos están promovidos ni autorizados por el gateway.
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Frontera externa y proveedores",
    "DeepSeek está integrado mediante un proxy endurecido; otros proveedores existen como configuración o legado y se muestran separados del core validado.",
    "Contrato común|Proxy o API|Modelo permitido|Rol híbrido|Auditoría y allowlist",
    "Aprovechar modelos frontera sin entregar secretos ni permitir modelos arbitrarios.",
    "DeepSeek en piloto · OpenAI/Gemini configurados · Claude Code como cliente",
  )}>
    <header>
      <div>
        <h3>Integraciones externas y frontera híbrida</h3>
        <p>Estado real por proveedor: piloto validado, configuración de plataforma o puente de protocolo.</p>
      </div>
    </header>
    <div class="model-grid focus-group">
      ${project.serverExternal.map((item) => renderServerModelCard(item, "external")).join("")}
    </div>
    <div class="info-strip is-warning">
      <b>Límite vigente:</b> el proxy Anthropic-compatible está activo en loopback y fue validado con DeepSeek V4, pero el proveedor frontera no está conectado al pipeline productivo final. Claude Code es el cliente; el modelo que responde es DeepSeek.
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Pipeline de agentes SERVER-IA",
    "Cinco roles colaboran con contratos JSON y validadores; una reparación puede ejecutarse si QA devuelve FAIL.",
    "Requerimiento|Analista|Arquitecto|Programador|DBA|QA independiente",
    "Resolver tareas verificables con responsabilidades separadas y sin escritura autónoma.",
    "5 roles · corrida final PASS",
  )}>
    <header>
      <div>
        <h3>Agentes especializados: funciones y controles</h3>
        <p>Cada agente tiene alias, contrato de salida, alcance y límite de seguridad explícitos.</p>
      </div>
    </header>
    <div class="agent-pipeline focus-group">
      ${project.serverAgents.map((item, index) => `
        <article class="agent-card focusable-block"
          ${helpAttrs(
            item.name,
            item.detail,
            "Entrada estructurada|Alias autorizado|Función del rol|Validador JSON|Evidencia o límite",
            `${item.name}: ${item.detail}`,
            `${item.output} · ${item.alias} · ${item.limit}`,
          )}>
          <div class="agent-head">
            <span>${String(index + 1).padStart(2, "0")}</span>
            <b>${escapeHtml(item.alias)}</b>
          </div>
          <h4>${escapeHtml(item.name)}</h4>
          <strong>${escapeHtml(item.output)}</strong>
          <p>${escapeHtml(item.detail)}</p>
          <small>${escapeHtml(item.limit)}</small>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Evidencia técnica de pruebas",
    "Los resultados separan pruebas de contrato, seguridad de herramientas, pipeline y componentes parciales.",
    "Componente|Prueba o benchmark|Resultado|Evidencia|Brecha",
    "Permitir que un evaluador reproduzca qué está probado y qué sigue parcial.",
    "Gateway, ToolBroker, roles y pipeline con evidencia",
  )}>
    <header>
      <div>
        <h3>Evidencia técnica: qué se probó realmente</h3>
        <p>Resultados verificables de gateway, aislamiento, roles, pipeline, frontera y RAG.</p>
      </div>
    </header>
    <div class="evidence-board focus-group">
      ${project.serverEvidence.map(([label, value, detail, score]) => `
        <article class="fact-card focusable-block"
          ${helpAttrs(
            label,
            detail,
            "Entrada controlada|Ejecución de pruebas|Resultado esperado|Resultado observado|Brecha o cierre",
            `${label}: ${value}. ${detail}`,
            `${value} · ${score}% de cierre`,
          )}>
          <div class="fact-head"><span>${escapeHtml(label)}</span><b>${escapeHtml(value)}</b></div>
          <p>${escapeHtml(detail)}</p>
          <div class="fact-track"><i style="width:${score}%"></i></div>
        </article>`).join("")}
    </div>
  </section>`;

const renderSecurityIADetail = () => `
  <section class="roadmap-section" ${helpAttrs(
    "Cobertura de reglas de SecurityIA",
    "El catálogo contiene 36 reglas separadas en Entra ID, postura/alertas y Exchange Online, con severidad crítica, alta, media, baja e informativa.",
    "Evidencia normalizada|Capacidades disponibles|Regla de cumplimiento|Severidad y marco|Hallazgo o no conclusión",
    "Medir cobertura real sin declarar cumplimiento cuando falta permiso o datos.",
    "36 reglas · 3 críticas · 12 altas",
  )}>
    <header>
      <div>
        <h3>Cobertura de cumplimiento: 36 reglas auditables</h3>
        <p>El motor no convierte permisos ausentes en falsos positivos: las capacidades omitidas producen reglas no concluyentes.</p>
      </div>
    </header>
    <div class="rule-layout">
      <div class="coverage-panel focus-group">
        ${project.securityRuleGroups.map((item) => `
          <article class="coverage-item focusable-block"
            ${helpAttrs(
              item.domain,
              item.detail,
              "Recolectar|Normalizar|Aplicar reglas|Calcular severidad|Persistir evidencia",
              `${item.count} de 36 reglas: ${item.detail}`,
              `${item.count} reglas · ${item.share}% del catálogo`,
            )}>
            <div class="coverage-head">
              <strong>${escapeHtml(item.domain)}</strong>
              <b>${item.count}</b>
            </div>
            <p>${escapeHtml(item.detail)}</p>
            <div class="coverage-track"><i style="width:${item.share}%"></i></div>
          </article>`).join("")}
      </div>
      <div class="severity-panel">
        <div class="severity-title">
          <span>Distribución por severidad</span>
          <strong>36</strong>
        </div>
        <div class="severity-grid focus-group">
          ${project.securitySeverity.map(([label, value, tone]) => `
            <article class="severity-card is-${tone} focusable-block"
              ${helpAttrs(
                label,
                `${value} reglas de severidad ${label.toLowerCase()} en el catálogo vigente.`,
                "Regla|Datos|Evaluación|Severidad|Hallazgo",
                `${value} reglas clasificadas como ${label.toLowerCase()}.`,
                `${value} reglas`,
              )}>
              <strong>${value}</strong>
              <span>${escapeHtml(label)}</span>
            </article>`).join("")}
        </div>
        <div class="framework-list">
          <b>Marcos mapeados</b>
          <span>CIS Microsoft 365</span><span>NIST 800-53</span><span>ISO 27001</span><span>Secure Score</span>
        </div>
      </div>
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Perfiles de mínimo privilegio",
    "SecurityIA comienza con tres app roles y amplía capacidades en cinco etapas acumulativas hasta 14 roles y 20 capacidades.",
    "Necesidad|Perfil mínimo|Permisos exactos|Capacidades|Consentimiento",
    "Solicitar únicamente los permisos que la etapa actual necesita y dejar visible lo omitido.",
    "5 perfiles · 3 a 14 app roles",
  )}>
    <header>
      <div>
        <h3>Escalera de permisos: mínimo privilegio por etapa</h3>
        <p>La cobertura crece de forma acumulativa y cada omisión queda registrada como exclusión de perfil.</p>
      </div>
    </header>
    <div class="profile-ladder focus-group">
      ${project.securityProfiles.map(([name, roles, capabilities, level, detail]) => `
        <article class="profile-card focusable-block ${name === "Piloto" ? "is-active" : ""}"
          ${helpAttrs(
            `Perfil ${name}`,
            detail,
            "Capacidad requerida|Perfil autorizado|App roles|Consentimiento|Ejecución o exclusión",
            `${name}: ${roles} app roles y ${capabilities} de 20 capacidades.`,
            `${roles} app roles · ${capabilities}/20 capacidades`,
          )}>
          <span class="profile-state">${name === "Piloto" ? "En piloto" : "Etapa acumulativa"}</span>
          <h4>${escapeHtml(name)}</h4>
          <div class="profile-numbers">
            <strong>${escapeHtml(roles)}</strong><small>app roles</small>
            <strong>${escapeHtml(capabilities)}</strong><small>capacidades</small>
          </div>
          <p>${escapeHtml(detail)}</p>
          <div class="profile-track"><i style="width:${level}%"></i></div>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Evidencia de pruebas SecurityIA",
    "La suite tiene 336 pruebas offline; en el clon actual pasan 332 y fallan cuatro por un archivo .env local contaminado, no por reglas o conectores.",
    "Prueba|Entrada aislada|Resultado|Cobertura|Hallazgo reproducible",
    "Hacer visible el estado real del repositorio y la causa exacta de los fallos.",
    "336 diseñadas · 332/336 en clon actual",
  )}>
    <header>
      <div>
        <h3>Evidencia de pruebas: cobertura y estado reproducible</h3>
        <p>Las pruebas no usan red, credenciales reales ni PostgreSQL real; simulan Graph y usan SQLite en memoria.</p>
      </div>
    </header>
    <div class="evidence-board focus-group">
      ${project.securityTests.map((item, index) => `
        <article class="fact-card focusable-block ${index === 1 ? "is-warning" : ""}"
          ${helpAttrs(
            item.label,
            item.detail,
            "Fixture aislado|Transporte simulado|Regla o componente|Resultado|Evidencia",
            `${item.label}: ${item.value}. ${item.detail}`,
            `${item.value} · ${index === 1 ? "Requiere limpiar .env" : "Evidencia disponible"}`,
          )}>
          <div class="fact-head"><span>${escapeHtml(item.label)}</span><b>${escapeHtml(item.value)}</b></div>
          <p>${escapeHtml(item.detail)}</p>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Estado del piloto real Entra ID",
    "El software, la aplicación y la criptografía están preparados; el intercambio de token sigue bloqueado y por eso todavía no hay evidencia real de Graph.",
    "Certificado|Aplicación Entra|Token app-only|Graph GET|Hallazgos PostgreSQL",
    "Separar lo verificado de lo pendiente y no presentar el piloto como auditoría completada.",
    "Piloto bloqueado por AADSTS700016",
  )}>
    <header>
      <div>
        <h3>Piloto real Entra ID: verificado frente a bloqueo</h3>
        <p>Estado honesto de la primera conexión: instalación y criptografía comprobadas, autenticación todavía pendiente.</p>
      </div>
    </header>
    <div class="pilot-board focus-group">
      ${project.securityPilot.map(([check, status, detail, ok]) => `
        <article class="pilot-check focusable-block ${ok ? "is-ok" : "is-blocked"}"
          ${helpAttrs(
            check,
            detail,
            "Configuración|Aplicación Entra|Certificado o token|Prueba de solo lectura|Resultado",
            `${check}: ${status}. ${detail}`,
            status,
          )}>
          <span class="pilot-icon">${ok ? "✓" : "!"}</span>
          <div>
            <div class="pilot-head"><strong>${escapeHtml(check)}</strong><b>${escapeHtml(status)}</b></div>
            <p>${escapeHtml(detail)}</p>
          </div>
        </article>`).join("")}
    </div>
  </section>`;

const renderMultiagentFramework = () => `
  <section class="roadmap-section devengine-visual" ${helpAttrs(
    "Diagrama funcional de DevEngine",
    "La imagen muestra el flujo real de 10 etapas, los cuatro agentes con sus modelos, la autooptimización activa, los límites de escritura y la persistencia post-run.",
    "Usuario y requerimiento|Intake y Pre-Flight|Codex y Cline|Guardrails y Workspace|Pruebas, arquitectura y QA|Manager y autooptimización",
    "Comprender de extremo a extremo cómo DevEngine transforma un requerimiento en software validado.",
    "Diagrama real · 1672 × 941",
  )}>
    <header>
      <div>
        <h3>Diagrama funcional real de DevEngine</h3>
        <p>Arquitectura implementada: pipeline, agentes/modelos, autooptimización, trazabilidad y política de iteración.</p>
      </div>
    </header>
    <figure class="devengine-artifact">
      <a href="assets/modules/devengine-flujo-funcional.png" target="_blank" rel="noopener"
         aria-label="Abrir el diagrama funcional de DevEngine en tamaño completo">
        <img src="assets/modules/devengine-flujo-funcional.png"
             alt="Diagrama funcional de DevEngine con el pipeline de diez etapas, agentes, modelos y autooptimización">
      </a>
      <figcaption>
        <span><b>10 etapas operativas</b> desde la entrada hasta Manager y persistencia post-run.</span>
        <span><b>4 agentes visibles</b> Codex, Cline, QA y Manager, más el orquestador que coordina el flujo.</span>
        <span><b>Autooptimización activa</b> memoria, métricas, routing, prompts, templates y assertions.</span>
      </figcaption>
    </figure>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Arquitectura implementada de DevEngine",
    "El orquestador Python conecta Intake, diagnóstico, analista, generador, guardrails, pruebas, arquitectura, QA, Manager y autooptimización.",
    "CLI / dashboard|DevOrchestrator|Intake, Codex, Cline|Guardrails, Workspace, Test Runner|QA, Manager y memoria",
    "Coordinar un pipeline completo y auditable que itera hasta cumplir la meta o conservar el mejor resultado.",
    "10 componentes principales",
  )}>
    <header>
      <div>
        <h3>Arquitectura implementada: agentes, validadores y orquestador</h3>
        <p>Los porcentajes representan el nivel de implementación verificado en código, documentación, pruebas y ejecución.</p>
      </div>
    </header>
    <div class="agentic-components focus-group">
      ${project.multiagentComponents.map(([name, detail, value], index) => `
        <article class="agentic-component focusable-block"
          ${helpAttrs(
            name,
            detail,
            "Entrada|Componente DevEngine|Responsabilidad|Evidencia|Estado",
            `${name}: ${detail}`,
            `${value}% implementado`,
          )}>
          <div class="agentic-component-head">
            <span>${String(index + 1).padStart(2, "0")}</span>
            <b>${value}%</b>
          </div>
          <h4>${escapeHtml(name)}</h4>
          <p>${escapeHtml(detail)}</p>
          <div class="agentic-track"><i style="width:${value}%"></i></div>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Etapas y responsabilidades del pipeline",
    "Cada etapa recibe y entrega datos estructurados; Codex no escribe archivos, Cline no se aprueba a sí mismo y QA/Manager controlan la salida.",
    "Intake|Pre-Flight|Codex|Cline|Guardrails y Workspace|Test Runner y Architecture|QA y Manager",
    "Separar análisis, generación, validación y decisión para evitar que una sola etapa controle todo el ciclo.",
    "10 etapas implementadas",
  )}>
    <header>
      <div>
        <h3>Pipeline y responsabilidades</h3>
        <p>El flujo real parte por Intake y Pre-Flight, continúa con Codex/Cline y cierra con validaciones independientes, QA y Manager.</p>
      </div>
    </header>
    <div class="agentic-roles focus-group">
      ${project.multiagentRoles.map(([name, output, detail], index) => `
        <article class="agentic-role focusable-block"
          ${helpAttrs(
            name,
            detail,
            "Entrada de etapa|Proceso|Salida estructurada|Validación|Siguiente etapa",
            `${name} entrega ${output}. ${detail}`,
            "Etapa implementada",
          )}>
          <span class="agentic-role-index">${String(index + 1).padStart(2, "0")}</span>
          <h4>${escapeHtml(name)}</h4>
          <strong>${escapeHtml(output)}</strong>
          <p>${escapeHtml(detail)}</p>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Flujo real y controles de calidad",
    "El pipeline ejecuta diez etapas y cada una produce evidencia; si el score no alcanza la meta, Manager decide continuar, detener o reiniciar.",
    "INTAKE|PRE-FLIGHT|CODEX|CLINE|GUARDRAILS y WORKSPACE|TEST RUNNER y ARCHITECTURE|QA y MANAGER",
    "Bloquear requisitos deficientes, detectar fallos temprano y conservar el mejor resultado entre iteraciones.",
    "10 etapas · máximo 3 iteraciones",
  )}>
    <header>
      <div>
        <h3>Flujo real de ejecución y validaciones</h3>
        <p>Pre-Flight puede detener el flujo; Test Runner y Architecture Validator aportan evidencia dura antes del score de QA.</p>
      </div>
    </header>
    <div class="agentic-stateflow focus-group">
      ${project.multiagentStates.map((state, index) => `
        <article class="agentic-state focusable-block ${["QA", "MANAGER"].includes(state) ? "is-gate" : index === 0 ? "is-start" : index === project.multiagentStates.length - 1 ? "is-done" : ""}"
          ${helpAttrs(
            state,
            state === "QA"
              ? "QA asigna score 0-100, feedback accionable, criterios y hallazgos causales."
              : state === "MANAGER"
                ? "Manager decide continue, stop o redo y conserva el mejor resultado."
                : `Estado del flujo: ${state}.`,
            "Entrada|Proceso de etapa|Artefacto generado|Evidencia|Siguiente etapa",
            `${state} forma parte del pipeline implementado y deja artefactos por corrida.`,
            `Paso ${index + 1} de ${project.multiagentStates.length}`,
          )}>
          <b>${String(index + 1).padStart(2, "0")}</b>
          <span>${escapeHtml(state)}</span>
        </article>`).join("")}
    </div>
    <div class="agentic-gates focus-group">
      ${project.multiagentGates.map(([name, detail]) => `
        <article class="agentic-gate focusable-block"
          ${helpAttrs(
            name,
            detail,
            "Entrada|Validación|Evidencia|Resultado|Impacto en score/decisión",
            `${name}: ${detail}`,
            "Control implementado",
          )}>
          <strong>${escapeHtml(name)}</strong>
          <p>${escapeHtml(detail)}</p>
        </article>`).join("")}
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Modelos activos y provider routing",
    "DevEngine usa configuración de agentes por rol y un proveedor OpenAI-compatible; ProviderRouter puede enrutar por complejidad y riesgo.",
    "Rol|Proveedor configurado|Modelo|Contrato de agente|Fallback y routing",
    "Combinar modelos adecuados para análisis, generación, validación y decisión sin acoplar el pipeline a uno solo.",
    "OpenAI/Codex · DeepSeek/Cline-QA · Gemini/Manager",
  )}>
    <header>
      <div>
        <h3>Agentes y modelos configurados</h3>
        <p>La configuración actual asigna un modelo principal por rol y conserva fallbacks; ProviderRouter añade selección por complejidad y riesgo.</p>
      </div>
    </header>
    <div class="agentic-provider-grid focus-group">
      ${project.multiagentProviders.map(([step, name, kind, detail]) => `
        <article class="agentic-provider focusable-block"
          ${helpAttrs(
            name,
            detail,
            "Rol DevEngine|Proveedor configurado|Modelo activo|Contrato JSON|Fallback y routing",
            `${name}: ${detail}`,
            `${step} · ${kind}`,
          )}>
          <span>${escapeHtml(step)}</span>
          <h4>${escapeHtml(name)}</h4>
          <b>${escapeHtml(kind)}</b>
          <p>${escapeHtml(detail)}</p>
        </article>`).join("")}
    </div>
    <div class="agentic-contract focus-group">
      <article class="agentic-message focusable-block"
        ${helpAttrs(
          "Contrato de validación",
          "El resultado de QA se valida antes de alimentar al Manager: score, feedback, criterios y hallazgos causales.",
          "Archivos generados|Test Runner|Architecture Validator|QA|VALIDATION_RESULT_SCHEMA",
          "Evitar respuestas libres ambiguas y asegurar que el feedback pueda convertirse en una siguiente acción.",
          "VALIDATION_RESULT_SCHEMA · versión 1",
        )}>
        <span>UNO DE LOS 10 CONTRATOS · VALIDACIÓN</span>
        <pre><code>{
  "score": 0,
  "feedback": "Hallazgos accionables para la siguiente iteración",
  "causal_findings": [
    { "issue": "...", "owner": "coder", "stage": "cline", "action": "..." }
  ],
  "criteria": [
    { "name": "test_runner", "status": "fail", "message": "...", "score": -10 }
  ]
}</code></pre>
      </article>
      <article class="agentic-message is-note focusable-block"
        ${helpAttrs(
          "Contrato de decisión del Manager",
          "Manager recibe score, riesgo y mejora esperada; devuelve continue, stop o redo y conserva el mejor resultado.",
          "QA score|Riesgo y feedback|Mejor resultado|MANAGER_DECISION_SCHEMA|Siguiente iteración",
          "Convertir el score en una decisión determinista y trazable sin perder el mejor intento.",
          "MANAGER_DECISION_SCHEMA · versión 1",
        )}>
        <span>10 CONTRATOS JSON VERSIONADOS</span>
        <ul>
          <li><b>Análisis:</b> plan, instrucciones, estructura y notas de Codex.</li>
          <li><b>Generación:</b> archivos y contenido de Cline, además de error estructurado.</li>
          <li><b>Validación:</b> score 0–100, criterios, feedback y hallazgos causales.</li>
          <li><b>Decisión:</b> action, risk_level, improvement_plan y best_score.</li>
          <li><b>Configuración y salida:</b> agentes, flujo, iteraciones y resultado final.</li>
        </ul>
      </article>
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Control operativo y autooptimización",
    "DevEngine limita la escritura, conserva evidencia, aplica política de iteraciones y aprende de cada corrida mediante memoria y calibración.",
    "Resultado de etapa|Guardrails y límites|QA score y feedback|Manager policy|Memoria y autooptimización",
    "Mantener el proceso seguro, reproducible y cada vez más preciso entre corridas.",
    "Control activo · autooptimización implementada",
  )}>
    <header>
      <div>
        <h3>Control operativo y autooptimización activa</h3>
        <p>La seguridad operativa se concentra en límites de escritura, validaciones duras, política de iteración y aprendizaje entre corridas.</p>
      </div>
    </header>
    <div class="agentic-controls focus-group">
      ${project.multiagentControls.map((item) => `
        <article class="agentic-control focusable-block"
          ${helpAttrs(
            item.title,
            item.detail,
            "Señal|Regla activa|Límite o política|Evidencia|Resultado",
            `${item.title}: ${item.detail}`,
            item.state,
          )}>
          <span>${escapeHtml(item.state)}</span>
          <h4>${escapeHtml(item.title)}</h4>
          <p>${escapeHtml(item.detail)}</p>
        </article>`).join("")}
    </div>
    <div class="agentic-data-policy">
      <span><b>ProjectMemory</b> memoria y snippets</span>
      <i>→</i>
      <span><b>MetricsTracker</b> latencia, tokens y costo</span>
      <i>→</i>
      <span class="is-approval"><b>Adaptive</b> umbrales, score y redo</span>
      <i>→</i>
      <span><b>Evolution</b> prompts, templates y routing</span>
    </div>
  </section>

  <section class="roadmap-section" ${helpAttrs(
    "Estado verificado y brechas",
    "La verificación separa capacidades implementadas de brechas concretas para no inflar el avance del proyecto.",
    "Código y pipeline|Pruebas ejecutadas|Resultado 111/112|Brechas identificadas|Siguiente cierre",
    "Reconocer un motor avanzado sin ocultar la prueba documental fallida ni la reparación pendiente del entorno virtual.",
    "111/112 pruebas · brecha documental y de entorno",
  )}>
    <header>
      <div>
        <h3>Estado verificado: fortalezas y brechas concretas</h3>
        <p>La verificación se basó en documentación, código, configuración y ejecución real de la suite de DevEngine.</p>
      </div>
    </header>
    <div class="agentic-status-board">
      <div class="agentic-status-column is-implemented focus-group">
        <h4>Implementado y verificado</h4>
        ${project.multiagentImplemented.map((item) => `
          <article class="agentic-status-item focusable-block"
            ${helpAttrs(
              "Avance verificado",
              item,
              "Código|Flujo|Prueba o ejecución|Evidencia|Estado",
              item,
              "Implementado en DevEngine",
            )}>
            <span>✓</span><p>${escapeHtml(item)}</p>
          </article>`).join("")}
      </div>
      <div class="agentic-status-column is-pending focus-group">
        <h4>Brechas identificadas</h4>
        ${project.multiagentPending.map((item) => `
          <article class="agentic-status-item focusable-block"
            ${helpAttrs(
              "Brecha pendiente",
              item,
              "Hallazgo|Impacto|Corrección|Prueba de cierre|Estado",
              item,
              "Pendiente de cierre",
            )}>
            <span>!</span><p>${escapeHtml(item)}</p>
          </article>`).join("")}
      </div>
    </div>
  </section>`;

const extraSection =
  activeKey === "server-ia"
    ? renderServerIADetail()
    : activeKey === "security-ia"
      ? renderSecurityIADetail()
      : activeKey === "programacion-multiagente"
        ? renderMultiagentFramework()
      : activeKey === "gestion-credito"
    ? renderCreditEmails()
    : activeKey === "eventos-syspro"
      ? renderEventCharts()
      : activeKey === "control-produccion"
        ? renderProductionControl()
        : activeKey === "planificacion-produccion"
          ? renderProductionPlanning()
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

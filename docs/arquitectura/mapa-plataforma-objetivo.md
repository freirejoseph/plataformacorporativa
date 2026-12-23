# Mapa de la Plataforma Corporativa Objetivo

El diagrama editable en Mermaid representa la misma arquitectura del archivo
`mapa-plataforma-objetivo.svg`.

```mermaid
flowchart TB
    U["Usuarios<br/>LAN · VPN · Internet"] --> CF["Cloudflare / TLS / WAF"]
    CF --> PC["Portal Corporativo"]
    U --> EID["Microsoft Entra ID<br/>OIDC · MFA · Acceso condicional"]
    EID --> SAI["SECURITY-AI<br/>Contexto · Autorización · Auditoría"]
    PC --> GW["API Gateway + sesión HttpOnly + CSRF"]
    GW <--> SAI
    GW --> AM["Accesos y Menús<br/>Usuarios · roles · grupos · opciones"]
    GW --> AUD["Auditoría transversal"]

    AM --> CAT
    subgraph CAT["Catálogo de portales y tableros"]
        direction LR
        subgraph OP["Operativos / MVP"]
            PCAT["Portal Corporativo"]
            AMCAT["Accesos y Menús"]
            COMP["Compras MVP"]
        end
        subgraph PRO["En proceso / integración"]
            COM["Comercial IA"]
            COT["Cotizador"]
            RRHH["RRHH y Marcación"]
            RESP["Respaldos SYSPRO"]
            DOC["Monitor de Documentos"]
            FIN["BG y PyG"]
            COST["Costos / BI"]
        end
        subgraph PLAN["Evolutivos"]
            INV["Inventario"]
            PRD["Producción"]
            FZ["Finanzas"]
            CXC["CxC / CxP"]
            REP["Reportes"]
            ADM["Administración"]
        end
    end

    CAT --> INT["Adaptadores de integración<br/>servidor a servidor · secretos fuera del navegador"]
    INT --> SYSPRO["SYSPRO ERP<br/>Producción · Inventario · Finanzas"]
    INT --> ODOO["Odoo RRHH<br/>Empleados · asistencia · nómina"]
    INT --> DB["SQL Server / SQLite<br/>Datos y staging"]
    INT --> M365["Microsoft Graph / Exchange<br/>lectura auditada"]
    INT --> SUP["Servicios de soporte<br/>SMTP · documentos · reportes · respaldos"]

    SAI -. "denegación prevalece" .-> AUD
    CAT -. "revalidar sesión y permiso" .-> SAI
```

## Principios representados

1. Entra ID autentica; SECURITY-AI decide; la Plataforma presenta.
2. Ningún portal se abre solo por ocultar o mostrar una tarjeta.
3. Cada destino vuelve a validar sesión, permiso y estado.
4. Las integraciones viven en el backend y nunca exponen credenciales al navegador.
5. Los portales nuevos se agregan al catálogo sin convertirse en una nueva autoridad de identidad.

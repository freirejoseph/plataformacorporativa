# Verificación de DevEngine

**Fecha:** 2026-12-25
**Proyecto fuente:** `D:\PROYECTOS\DevEngine`
**Bloque del portal:** `programacion-multiagente`

## Identificación

DevEngine es el proyecto real detrás del bloque de Programación Multiagente.
No es sólo una especificación: incluye orquestador Python, agentes,
proveedores, contratos JSON, plantillas, autooptimización, dashboard,
pruebas y empaquetado.

## Evidencia funcional

- Pipeline de 10 etapas:
  `Intake → Pre-Flight → Codex → Cline → Guardrails → Workspace → Test Runner → Architecture Validator → QA → Manager`.
- Agentes y modelos configurados:
  - Codex/OpenAI para análisis y planificación.
  - Cline y QA sobre DeepSeek para generación y validación.
  - Manager sobre Gemini para continuar, detener o rehacer.
  - DevOrchestrator coordina el loop y conserva el mejor resultado.
- Diez contratos JSON versionados en `contracts/json_contracts.py`.
- Ocho arquetipos de proyecto y plantillas versionadas.
- Autooptimización activa: memoria, métricas, incremental, umbrales,
  scoring, routing, prompts, snippets, evolución de templates y assertions.
- Dashboard, monitor de progreso, empaquetado PyInstaller y artefactos
  trazables por corrida.

## Imagen verificada

- Fuente: `D:\PROYECTOS\DevEngine\docs\DevEngine_Flujo_Funcional.png`.
- Dimensiones: `1672 × 941`.
- Copia en el portal:
  `apps/portal-corporativo/assets/modules/devengine-flujo-funcional.png`.
- SHA-256 coincide entre fuente y copia:
  `59917C8AFF33A88B6AC1E63CA54FEF15A476056C857DBBF411793FC03B19A333`.
- La imagen se muestra en la claqueta y en la ficha explicativa.

## Pruebas

Comando efectivo, usando las dependencias existentes del entorno virtual:

```powershell
$env:PYTHONPATH='D:\PROYECTOS\DevEngine\.venv\Lib\site-packages'
py -3 -m pytest -q
```

Resultado:

- `112` pruebas recolectadas.
- `111 passed`.
- `5 subtests passed`.
- `1 failed`: `test_skills_are_generic`, porque
  `skills/SKILL_Feedback.md` todavía menciona el token legado
  `LEERDIRECTORIOS`.

El ejecutable `python.exe` del entorno virtual no está presente; las
dependencias sí existen y se usaron mediante `PYTHONPATH`. No se instalaron
ni modificaron dependencias durante la verificación.

## Estado publicado

- El bloque se denomina **DevEngine · Programación Multiagente**.
- Avance estimado: **86 %**.
- Estado: pipeline completo y autooptimización activa, con 111/112 pruebas.
- Verificado en Chrome: imagen cargada, 10 etapas, 10 responsabilidades,
  10 componentes, 6 controles, 3 grupos de modelos y ayuda contextual.

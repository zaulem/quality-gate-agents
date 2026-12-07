# AI Development Log

Registro de cómo se usó la IA para construir este proyecto: qué se le pidió a cada agente, qué produjo y qué revisó o corrigió el humano.

Formato de cada entrada:

```markdown
### AAAA-MM-DD — Título de la tarea (Issue #N)
- **Agente/herramienta:** Claude Code / Copilot / otro
- **Objetivo:** qué se le pidió
- **Prompt (resumen):** instrucción principal
- **Resultado del agente:** qué produjo
- **Revisión humana:** qué se aceptó, qué se corrigió y por qué
- **Evidencia:** commit, PR o salida de pruebas
```

---

## Entradas

### 2026-11-23 — Definición del tema (fase 1)
- **Agente/herramienta:** Claude (chat)
- **Objetivo:** analizar opciones de tema y redactar la propuesta.
- **Resultado del agente:** propuesta de tres agentes con control de calidad; varias redacciones del tema.
- **Revisión humana:** Samuel validó la idea con otra IA, que detectó que la "confianza" autodeclarada por un LLM no es una métrica confiable; se corrigió el diseño para que la revisión humana dependa de señales objetivas. Samuel ajustó la redacción final antes de enviarla.
- **Evidencia:** tema enviado al profesor por MS Teams.

### 2026-11-30 — Outcome y diagrama de arquitectura (fase 2)
- **Agente/herramienta:** Claude (chat) + conector de draw.io
- **Objetivo:** redactar el problema y el resultado esperado, y diseñar el diagrama de alto nivel.
- **Resultado del agente:** `outcome.md` y diagrama en draw.io.
- **Revisión humana:** Samuel detectó errores de flujo en el diagrama (el Revisor aparecía dos veces, el MCP no devolvía respuesta, el Revisor evaluaba antes de ejecutar las pruebas), colores que no se distinguían, una leyenda que no coincidía con los colores y una línea punteada sin explicar. Se rediseñó con el orquestador como centro y flechas de ida y vuelta.
- **Evidencia:** `specs/outcome.md` y diagrama enviados al profesor.

### 2026-12-06 — Documentación base y decisiones de diseño (fase 3, inicio)
- **Agente/herramienta:** Claude (chat)
- **Objetivo:** redactar la documentación de contexto e instrucciones para el agente de desarrollo (`CLAUDE.md` y `docs/`).
- **Resultado del agente:** `CLAUDE.md`, cinco documentos en `docs/` y la plantilla de `AI-LOG.md`.
- **Revisión humana:** Samuel revisó la documentación y detectó cinco vacíos que impedían construir: no había umbrales del control de calidad, ni formato para el JSON del revisor, ni formato para las especificaciones, ni definición de "sin controles" en la comparación, ni regla sobre reintentos. Se definieron en `specs/business-rules.md` y `specs/api.md`. En la comparación se ajustó la propuesta inicial ("solo implementador") para incluir al planificador en ambos modos, de modo que la única diferencia sean los controles.
- **Evidencia:** `specs/business-rules.md`, `specs/api.md`.

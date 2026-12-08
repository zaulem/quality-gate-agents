# Política del AI Development Log

El registro está en [`AI-LOG.md`](../AI-LOG.md), en la raíz del repositorio. Esta página define cómo se lleva.

## Qué se registra

- Una entrada por tarea, en el mismo PR que la tarea, no después.
- Qué se pidió, qué produjo el agente y, sobre todo, **qué revisó o corrigió el humano y por qué**. Las correcciones son lo más valioso del log.

## Formato

```markdown
### AAAA-MM-DD — Título de la tarea (Issue #N)
- **Agente/herramienta:** Claude Code / Copilot / otro
- **Objetivo:** qué se le pidió
- **Prompt (resumen):** instrucción principal
- **Resultado del agente:** qué produjo
- **Revisión humana:** qué se aceptó, qué se corrigió y por qué
- **Evidencia:** commit, PR o salida de pruebas
```

## Agentes que participan

| Agente | Uso | Se registra en el log |
|---|---|---|
| Claude (chat) | Tema, outcome, diagrama y documentación inicial | Sí |
| Claude Code (VS Code) | Agente de desarrollo: specs, código, pruebas, issues y PRs | Sí |
| Agentes del producto (planificador, implementador, revisor) | Parte de la aplicación | No: sus resultados se guardan en la base de datos (`data-model.md`) |

## Cómo se identifica el autor

- Commits del agente: terminan con `Co-Authored-By: Claude …`.
- Issues y PRs: etiqueta `agente` o `humano`, y la sección "Quién la resuelve" o "Autor del cambio".
- Detalle de convenciones: `docs/03-flujo-de-trabajo.md`.

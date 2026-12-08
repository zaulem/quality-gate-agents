# 03 — Flujo de trabajo: documentación, GitHub y aprobación humana

## Principio rector

Samuel es el director del proyecto. Los agentes proponen y ejecutan tareas acotadas; **toda decisión, commit, PR y merge requiere su aprobación explícita.**

## Ciclo de cada tarea

1. **Issue:** toda tarea nace como un issue en GitHub, con objetivo y criterios de aceptación.
2. **Spec:** si la tarea cambia comportamiento, primero se actualiza la spec correspondiente en `specs/` y Samuel la aprueba.
3. **Rama:** se crea una rama desde `main` para el issue.
4. **Propuesta:** el agente explica qué va a hacer y espera la orden de implementar.
5. **Implementación:** cambios acotados al issue, con sus pruebas.
6. **Verificación:** se ejecutan las pruebas y se muestra la salida real.
7. **Revisión humana:** Samuel revisa el diff y aprueba o pide cambios.
8. **Commit y push:** solo con aprobación.
9. **PR:** hacia `main`, con la plantilla completa. El CI debe estar en verde.
10. **Merge:** solo lo hace o lo autoriza Samuel.
11. **AI-LOG:** se registra lo que hizo el agente y lo que corrigió Samuel.

## Issues

- Título claro y en español: `[tipo] descripción`, por ejemplo `[nucleo] Implementar control de calidad determinista`.
- Cuerpo: objetivo, criterios de aceptación y specs relacionadas.
- Etiquetas sugeridas: `spec`, `nucleo`, `agentes`, `app`, `docs`, `tests`, `bug`, y `agente` o `humano` según quién lo resuelve.

## Ramas

- `main` siempre estable. No se hace push directo a `main`.
- Una rama por issue: `tipo/numero-descripcion`. Ejemplos:
  - `feat/12-control-calidad`
  - `docs/3-specs-iniciales`
  - `fix/18-encoding-windows`
  - `test/20-pruebas-orquestador`

## Commits: identificar humano y agente

Formato del mensaje, en español:

```
tipo(alcance): descripción breve en imperativo

Detalle opcional de qué cambió y por qué.

Refs #numero-de-issue
```

Tipos: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`.

**Cómo se distingue el autor:**
- **Commit hecho por un agente** (con aprobación de Samuel): agregar al final del mensaje la línea
  ```
  Co-Authored-By: Claude <noreply@anthropic.com>
  ```
- **Commit hecho por Samuel** sin código generado por un agente: sin esa línea.

Un commit por cambio lógico. No mezclar varias tareas en un solo commit.

## Pull Requests

- Título: el del issue.
- Descripción con esta estructura:

```markdown
## Objetivo
## Issue relacionado
Closes #N
## Autor del cambio
- [ ] Humano
- [ ] Agente (indicar cuál) con revisión humana
## Specs afectadas
## Pruebas ejecutadas
(salida real o resumen: X de Y aprobadas)
## Riesgos
## Checklist
- [ ] Cumple los criterios de aceptación del issue
- [ ] Specs actualizadas si cambió el comportamiento
- [ ] Pruebas en verde en local y en CI
- [ ] Sin claves, tokens ni datos personales
- [ ] AI-LOG actualizado
- [ ] Revisión humana realizada
```

- El merge requiere: CI en verde, checklist completo y aprobación de Samuel.
- Como el proyecto es individual, GitHub no permite aprobar tu propio PR; la revisión humana se deja como comentario en el PR (**Submit review → Comment**).

## Documentación (Spec-Driven Development)

- La documentación se escribe **antes** del código y se actualiza **con** el código, nunca al final.
- Specs obligatorias en `specs/`:

| Archivo | Contenido |
|---|---|
| `outcome.md` | Problema y resultado esperado (ya entregado en la fase 2) |
| `architecture.md` | Arquitectura, diagrama v1 y v2, decisiones tomadas y su justificación |
| `business-rules.md` | Reglas del control de calidad y del flujo |
| `acceptance-criteria.md` | Criterios numerados (AC01, AC02…) y la prueba que cubre cada uno |
| `data-model.md` | Tablas de SQLite, campos y relaciones |
| `api.md` | Qué recibe y qué devuelve cada componente |
| `ai-log.md` | Política del AI Development Log (el registro está en `AI-LOG.md`) |

- **Trazabilidad:** cada criterio de aceptación debe apuntar a la prueba que lo verifica.
- **Cambios de herramienta:** se registran en `architecture.md` con fecha, motivo y efecto, y se actualiza el diagrama (versión 2).
- **README.md** al final: qué es, cómo instalar, cómo ejecutar, cómo correr las pruebas, estructura y créditos.

## AI-LOG.md (AI Development Log)

Se escribe **mientras se trabaja**, una entrada por tarea:

```markdown
### AAAA-MM-DD — Título de la tarea (Issue #N)
- **Agente/herramienta:** Claude Code / Copilot / otro
- **Objetivo:** qué se le pidió
- **Prompt (resumen):** instrucción principal
- **Resultado del agente:** qué produjo
- **Revisión humana:** qué se aceptó, qué se corrigió y por qué
- **Evidencia:** commit, PR o salida de pruebas
```

Lo que más valor tiene en el log son las correcciones: dónde se equivocó el agente y cómo se detectó.

## Seguridad antes de cada push

- `git status` y `git diff` revisados.
- Sin claves, tokens ni datos personales.
- Sin archivos temporales (`__pycache__`, sandbox, bases de datos locales de prueba, salvo las aprobadas).
- `git diff --check` sin errores.

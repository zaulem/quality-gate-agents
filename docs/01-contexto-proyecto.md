# 01 — Contexto del proyecto

## Datos académicos

| Campo | Valor |
|---|---|
| Tipo | Proyecto final universitario, **individual** |
| Universidad | Universidad Tecnológica de Panamá (UTP), Facultad de Ingeniería de Sistemas Computacionales |
| Carrera | Licenciatura en Desarrollo y Gestión de Software |
| Asignatura | Tópicos Especiales II (DSaIA-242) |
| Profesor | Regis Rivera |
| Grupo | 1GS242 |
| Estudiante | Samuel Sáenz |
| Pregunta guía del curso | ¿Cómo podemos utilizar IA con multiagentes para acelerar el ciclo completo de desarrollo de software sin sacrificar calidad? |

## Tema aprobado (no se puede cambiar)

> Desarrollo de un sitio web en Python que utiliza tres agentes de IA (planificador, implementador y revisor), coordinados por un orquestador y con acceso a especificaciones vía MCP, para generar funciones o módulos pequeños de software y evaluar su calidad mediante pruebas automatizadas, cobertura, criterios de aceptación y pruebas para medir su eficacia, incorporando controles deterministas, revisión humana y una comparación de resultados.

**Regla del profesor:** el tema es fijo; las herramientas pueden cambiar. Si una herramienta se reemplaza, se agrega o sobra, se documenta y se refleja en la versión 2 del diagrama de arquitectura.

## Qué se busca crear

Una herramienta web en la que el desarrollador elige la especificación de una función o módulo pequeño en Python, y un equipo de agentes de IA la convierte en código con sus pruebas. Antes de entregar el resultado, la herramienta lo inspecciona con reglas fijas, sin IA, y decide si se acepta, si se rechaza o si necesita la revisión del desarrollador.

Funciona como una **línea de producción con control de calidad**: la IA fabrica rápido, los controles inspeccionan, y la persona solo interviene cuando la inspección encuentra algo dudoso.

## Problema que resuelve

Los asistentes de IA generan código rápido, pero no garantizan que sea correcto ni que cumpla lo pedido. El desarrollador queda entre dos malas opciones: aceptar el código confiando en la IA, o revisarlo todo a mano y perder el tiempo ahorrado. Además, las pruebas que genera la propia IA pueden pasar sin verificar lo importante.

## Resultado esperado

Que el desarrollador pase de una especificación a un módulo funcionando en menos tiempo, sabiendo con evidencia si el resultado cumple o no, y cuándo necesita revisarlo personalmente.

**Cómo se mide:**
- Tiempo desde la especificación hasta el código aceptado.
- Defectos detectados por pruebas independientes (ocultas), con y sin controles.
- Porcentaje de casos que necesitaron revisión humana.

## Alcance

**Incluye:**
- Funciones o módulos pequeños en Python.
- Especificaciones definidas previamente, servidas por MCP.
- Tres agentes con roles separados, un orquestador y un control de calidad determinista.
- Revisión humana desde la interfaz web.
- Comparación de resultados con y sin controles.

**No incluye:**
- Aplicaciones completas.
- Otros lenguajes de programación.
- Integración automática a repositorios en producción.
- Usuarios múltiples, inicio de sesión o despliegue en servidores públicos.

## Entregables exigidos por el profesor

| Entregable | Dónde vive |
|---|---|
| Repositorio Git con uso de ramas | GitHub |
| Historial de cambios | Historial de commits y PRs |
| Issues | GitHub Issues |
| Commits identificables (humano / agente) | Convención en `docs/03-flujo-de-trabajo.md` |
| PRs (humano y/o agente) | GitHub Pull Requests |
| Pruebas unitarias y automatizadas | `tests/` + GitHub Actions |
| Modelo de datos | `specs/data-model.md` |
| Diagrama de arquitectura final | `specs/architecture.md` + imagen |
| README | `README.md` |
| AI Development Log | `AI-LOG.md` |
| Specs: outcome, architecture, business-rules, api, acceptance-criteria, ai-log | `specs/` |

## Presentación y evaluación

- **Fecha:** lunes 14 de diciembre de 2026, de 6:30 a 8:30 PM, salón 3-418. Puntualidad y asistencia cuentan.
- **Entrega en MS Teams:** la asignación vence el **14 de diciembre a las 5:30 PM** (el PDF menciona el 16; se trabaja con la fecha más temprana).
- **Duración:** máximo 4 minutos, con un máximo de 5 láminas, que incluyan:
  - Diagrama de arquitectura original y final (si hubo cambios).
  - 4 elementos de los entregables, a elección.
  - AI Development Log.
  - Demo del proyecto.
- **Calificación:** 40% repositorio, issues, commits, specs, aplicación y temas aplicados; 60% presentación y respuestas a preguntas.

## Temas del curso que el proyecto aplica

| Tema (laboratorio) | Aplicación en el proyecto |
|---|---|
| Agentes de IA con herramientas (Lab 8) | Ciclo del orquestador con los agentes |
| MCP (Labs 8 y 16) | Servidor de especificaciones de solo lectura |
| Skills (Lab 9) | Criterios del agente revisor |
| Agente CLI (Lab 10) | Claude Code como motor y como asistente de desarrollo |
| Agente cloud (Lab 12) | Opcional: algún issue resuelto por un agente cloud |
| Spec-Driven Development (Lab 13) | Specs antes del código, trazabilidad criterio → prueba |
| Salida estructurada + reglas (Lab 14) | El revisor devuelve JSON validado; las reglas deciden |
| Decisiones tipadas y umbrales (Lab 15) | Umbrales del control de calidad y ruta a revisión humana |
| Multiagentes + CI (Lab 16) | Tres roles separados, PRs y GitHub Actions |

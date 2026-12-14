# Historial de cambios

Cambios del proyecto, de lo más reciente a lo más antiguo. Cada etapa enlaza a sus pull requests, donde están el detalle y la evidencia de las pruebas.

- **Formato:** basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/), con tres tipos de cambio: **Agregado**, **Cambiado** y **Corregido**.
- **Etapas en vez de versiones:** el proyecto no publica versiones numeradas, así que los cambios se agrupan por etapa de trabajo.
- **Fechas:** son las del trabajo registrado en [AI-LOG.md](AI-LOG.md). El AI-LOG cuenta además cómo se usó la IA en cada tarea; este archivo solo dice qué cambió.

---

## 2026-12-13 — Modo libre, experimento final y documentación

### Agregado
- **Página Generar** para pedir una función propia: se describe con una frase, un asistente propone la especificación (nombre, firma, descripción y reglas) y la persona revisa, corrige y aprueba cada regla antes de generar. El formulario también se puede llenar a mano. ([#36])
- **Peticiones libres** guardadas en `solicitudes/`, validadas sin IA y servidas por el servidor MCP sin listarlas. Siempre se ejecutan con controles y quedan fuera de la comparación, porque no tienen pruebas ocultas. ([#36])
- **Identificadores con el nombre de la función** para las peticiones libres: `contar-letra-006-libre` y el módulo `contar_letra_006.py`. ([#36])
- **Copia de la especificación** en cada ejecución (columna `especificacion`), visible en el Historial en una pestaña propia, junto con la columna «Función». Las bases anteriores reciben la columna sin perder datos. ([#36])
- **Botones tras un rechazo o error** en Generar: «Generar de nuevo» y «Ajustar la especificación». ([#36])
- **Botón «Nueva petición» también arriba** del resultado, y el identificador con que se guardó la petición. ([#36])
- **Descripción del Historial** y una línea en «Cómo leer esta comparación» que explican qué son las peticiones libres. ([#36])
- **Guía en la revisión humana** cuando la mutación no se pudo medir: indica qué revisar. El campo «Quién decide» explica qué ingresar. ([#36])
- **Comparación final del experimento:** 18 ejecuciones, con las 3 especificaciones en los dos modos, 3 veces cada una. ([#36])
- **Comparación por modelo:** solo cuenta las ejecuciones del modelo configurado y avisa cuántas de otros modelos quedan fuera. ([#37])
- **README completo:** instalación, ejecución, cambio de modelo, pruebas, resultados, seguridad y límites conocidos. ([#39])
- **Este historial de cambios.** ([#41])
- **Diagrama de arquitectura v2**, con el asistente de especificaciones, las solicitudes libres y las pruebas ocultas. La v1 se conserva como historial. ([#43])

### Cambiado
- **La página Ejecutar pasa a llamarse Experimento**, y la barra de progreso queda en un módulo compartido con Generar. ([#36])
- **Textos de la interfaz en tono impersonal**, sin tratar de «tú» a quien la usa. ([#36])
- **Motivo de la regla RN-05.11 más claro:** «Las pruebas pasan, pero no se pudo comprobar que detecten errores». ([#36])

### Corregido
- **Doble clic en Generar:** mientras corría la ejecución, el formulario seguía a la vista y un segundo clic guardaba otra petición y reiniciaba la ejecución. Ahora el formulario desaparece y el segundo clic se ignora. ([#36])
- **Funciones cuyo nombre empieza con `test`:** su módulo se trataba como archivo de pruebas y el código correcto se habría rechazado. Ahora llevan el prefijo `funcion_`. ([#37])
- **En Experimento, el error de una ejecución quedaba en pantalla** al elegir otra especificación o modo. ([#37])
- **La migración de la base podía fallar** si dos conexiones agregaban la columna a la vez. ([#37])
- **El servidor MCP no revisaba la forma de los criterios** de una petición libre. ([#37])
- **El avance de una petición libre anunciaba una medición «para la comparación»** que no aplica. ([#37])

---

## 2026-12-09 — Interfaz web

### Agregado
- **Interfaz en Streamlit** con las páginas Ejecutar, Historial y Comparación, y el detalle de cada ejecución. ([#34])
- **Revisión humana desde la web:** formulario para aprobar o rechazar las ejecuciones que la necesitan. ([#34])
- **Tema claro y oscuro** con un switch de sol y luna que cambia sin recargar, y submenú de navegación propio. ([#34])
- **Barra de progreso con la lista de etapas,** incluidas las omitidas por rechazo seguro. ([#34])
- **Historial con filtros.** **Comparación** con conclusión calculada, tabla por especificación, ejecuciones a revisar y aviso de corridas desbalanceadas. ([#34])
- **Configuración de privacidad:** solo `localhost` y sin estadísticas de uso. ([#34])

---

## 2026-12-08 / 09 — Núcleo y agentes

### Agregado
- **Control de calidad determinista:** las 11 reglas de RN-05 evaluadas en orden, con umbrales como constantes. ([#20])
- **Ejecutor en sandbox** fuera del repositorio, con cobertura y tiempo límite de 30 s. También ejecuta las pruebas ocultas. ([#22])
- **Mutador propio con `ast`:** un mutante por operador y 10 s por mutante. ([#24])
- **Base de datos SQLite, métricas de la comparación y servidor MCP de solo lectura** con su cliente. ([#26])
- **Cliente único de IA** con las opciones de aislamiento de Claude Code, **los tres agentes** (planificador, implementador y revisor) y **sus skills**. ([#28])
- **Orquestador:** una sola función para los dos modos, pruebas ocultas al final y uso por consola. ([#32])
- **Rechazo seguro:** no se mide la mutación ni se consulta al revisor si el rechazo ya es seguro. ([#32])
- **Métrica «rechazo de código correcto»** y **salida de las pruebas** guardada en cada ejecución. ([#32])

### Cambiado
- **Ejemplos del catálogo** cambiados para que no repitan los valores de las pruebas ocultas. ([#30])

---

## 2026-12-07 / 08 — Especificaciones

### Agregado
- **Arquitectura** (`specs/architecture.md`): componentes, flujo, herramientas y las decisiones D1 a D5. ([#8])
- **Modelo de datos, criterios de aceptación (AC01 a AC34) y política del AI-LOG.** ([#12])
- **Catálogo con sus pruebas ocultas:**
  - `tarifa-envio`, con 17 pruebas ([#14]);
  - `comparar-versiones`, con 11 ([#16]);
  - `validar-fecha`, con 12 ([#18]).

### Cambiado
- **Reglas de negocio y API:**
  - convención `test_<id>_` para ligar cada prueba con su criterio;
  - mutación no medible cuando hay 0 mutantes;
  - mutante detectado también por tiempo agotado;
  - regla RN-10 de errores;
  - contrato del cliente de IA. ([#10])

---

## 2026-12-06 — Base del proyecto

### Agregado
- **Repositorio con la estructura de carpetas** y la documentación base: `CLAUDE.md`, `docs/`, `specs/` y `AI-LOG.md`. ([#2])
- **Configuración del repositorio:** `.gitignore`, `requirements.txt`, plantillas de issues y pull requests, CI con GitHub Actions, etiquetas y prueba de estructura. ([#4])
- **Registro de la verificación inicial** del entorno y de `claude -p`, con las opciones de aislamiento confirmadas. ([#6])

---

## Antes del repositorio

- **2026-11-30:** problema y resultado esperado (`specs/outcome.md`) y la versión 1 del diagrama de arquitectura (`specs/img/arquitectura-v1.jpg`).
- **2026-11-23:** definición y envío del tema del proyecto.

[#2]: https://github.com/zaulem/quality-gate-agents/pull/2
[#4]: https://github.com/zaulem/quality-gate-agents/pull/4
[#6]: https://github.com/zaulem/quality-gate-agents/pull/6
[#8]: https://github.com/zaulem/quality-gate-agents/pull/8
[#10]: https://github.com/zaulem/quality-gate-agents/pull/10
[#12]: https://github.com/zaulem/quality-gate-agents/pull/12
[#14]: https://github.com/zaulem/quality-gate-agents/pull/14
[#16]: https://github.com/zaulem/quality-gate-agents/pull/16
[#18]: https://github.com/zaulem/quality-gate-agents/pull/18
[#20]: https://github.com/zaulem/quality-gate-agents/pull/20
[#22]: https://github.com/zaulem/quality-gate-agents/pull/22
[#24]: https://github.com/zaulem/quality-gate-agents/pull/24
[#26]: https://github.com/zaulem/quality-gate-agents/pull/26
[#28]: https://github.com/zaulem/quality-gate-agents/pull/28
[#30]: https://github.com/zaulem/quality-gate-agents/pull/30
[#32]: https://github.com/zaulem/quality-gate-agents/pull/32
[#34]: https://github.com/zaulem/quality-gate-agents/pull/34
[#36]: https://github.com/zaulem/quality-gate-agents/pull/36
[#37]: https://github.com/zaulem/quality-gate-agents/pull/37
[#39]: https://github.com/zaulem/quality-gate-agents/pull/39
[#41]: https://github.com/zaulem/quality-gate-agents/pull/41
[#43]: https://github.com/zaulem/quality-gate-agents/pull/43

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

### 2026-11-30 — Outcome y diagrama de arquitectura (Issue #7)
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

### 2026-12-06 — Verificación inicial del entorno y de `claude -p` (fase 0, previa al repositorio)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** analizar la documentación, detectar vacíos y comprobar que las herramientas funcionan antes de programar.
- **Prompt (resumen):** "Analiza la carpeta sin construir nada; investiga qué nos hace falta y verifícalo; investiga `claude -p` y qué se necesita."
- **Resultado del agente:** revisó versiones y dependencias, leyó `claude --help`, y ejecutó scripts de prueba en una carpeta temporal fuera del proyecto: llamadas a `claude -p` desde Python, un `CLAUDE.md` "trampa" para probar el aislamiento, salida estructurada con `--json-schema`, `unittest` + `coverage` con tiempo límite, y MCP en memoria y por stdio. Señaló vacíos pendientes: la regla RN-05.8 depende solo del revisor (no es determinista), falta el formato de salida del implementador y la comparación puede no mostrar diferencias si las especificaciones son fáciles.
- **Revisión humana:** Samuel pidió analizar antes de construir y decidió que el repositorio viviera en una carpeta aparte. Se confirmaron las herramientas previstas, sin cambios. Hallazgo: el diseño original confiaba solo en el sandbox fuera del repo, pero la prueba mostró que sin `--safe-mode` el agente sí hereda el `CLAUDE.md` de su carpeta; se adoptó `--safe-mode --tools ""` como primera capa de protección.
- **Evidencia:** `docs/04-verificacion-inicial.md` (resultados y tiempos).

### 2026-12-06 — Repositorio y estructura de carpetas (Issue #1)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** clonar el repositorio, crear la estructura de carpetas y mover la documentación.
- **Prompt (resumen):** "Crea las carpetas necesarias y mueve lo que se tenga que mover al repositorio, que primero tienes que clonar."
- **Resultado del agente:** propuso qué archivos son entregables y cuáles material personal, clonó el repo, creó las carpetas del proyecto y una carpeta `sandbox/` fuera del repo, movió `CLAUDE.md`, `AI-LOG.md`, `docs/` y `specs/`, y renombró el diagrama como `specs/img/arquitectura-v1.jpg`.
- **Revisión humana:** Samuel cuestionó si `CLAUDE.md` y `docs/` eran contexto del proyecto o instrucciones para el agente; tras revisar el PDF del profesor (que pide "Skills / Markdowns") se decidió subirlos. El PDF del profesor se dejó fuera del repo público. Samuel subió el cambio él mismo; luego corrigió el título del issue, al que le faltaba el prefijo `[docs]`, y señaló que el cuerpo del commit era innecesariamente largo: se acordó que el cuerpo solo se use para explicar decisiones.
- **Evidencia:** commit `9cc0f6f`, PR #2.

### 2026-12-06 — Configuración del repositorio (Issue #3)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** agregar `.gitignore`, `requirements.txt`, plantillas de issue y PR, CI y etiquetas.
- **Prompt (resumen):** "Sigamos con lo que se debe hacer" (fase 1 del plan), con aprobación de Samuel para subirlo.
- **Resultado del agente:** creó los archivos, una prueba `tests/test_estructura.py` (sin pruebas, `unittest` en Python 3.12 termina con error y el CI saldría en rojo), las etiquetas en GitHub, el issue, el commit, el push y el PR.
- **Revisión humana:** Samuel pidió explicar por qué aparecían "opciones" si todo parecía decidido: se aclaró que la prueba de estructura no estaba en el plan y, por la regla de no agregar alcance, requería su aprobación. Samuel revisó el PR (revisión tipo Comment) e hizo el merge.
- **Evidencia:** commit `8a97ef3`, PR #4, CI en verde (1 de 1 pruebas).

### 2026-12-06 — Registro de la verificación y puesta al día del AI-LOG (Issue #5)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** registrar en la documentación lo hecho en las fases 0 y 1.
- **Prompt (resumen):** "Registremos las cosas que nos faltan."
- **Resultado del agente:** marcó el checklist de `docs/04` con la evidencia, actualizó el estado de herramientas en `docs/02`, anotó en `CLAUDE.md` §7 las opciones confirmadas de `claude -p` y agregó las entradas de este log.
- **Revisión humana:** Samuel preguntó si se estaba guardando lo que se hacía y por qué no se usaba el AI-LOG. El agente había pospuesto el registro a un issue aparte, contra la regla 10 de `CLAUDE.md`. Se corrigió: desde ahora cada PR incluye su entrada en este log.
- **Evidencia:** PR del issue #5.

### 2026-12-07 — Spec de arquitectura (Issue #7)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** escribir `specs/architecture.md` a partir de `docs/02` y registrar las decisiones pendientes.
- **Prompt (resumen):** "Acepto lo de la arquitectura; analiza primero antes de hacer algo."
- **Resultado del agente:** redactó la spec con componentes, flujo, herramientas, estructura y cinco decisiones (D1 a D5: motor, aislamiento, modelo Sonnet, cliente único de IA y mutador propio con `ast`). Borró `docs/02`, cuyo contenido pasó a la spec, y actualizó las referencias en `CLAUDE.md` y la prueba de estructura.
- **Revisión humana:** Samuel aprobó Sonnet por ser más ligero para tareas simples y preguntó si alguien que clone el repo podría usar su propia IA. El agente propuso dejar el sistema preparado para cambiar de proveedor; Samuel lo descartó por agregar alcance sin aportar al proyecto. Se dejó solo la posibilidad de cambiar el modelo de Claude, y el cliente único se justificó por seguridad y pruebas en el CI. Samuel autorizó borrar `docs/02`.
- **Evidencia:** PR de este issue.

### 2026-12-08 — Ajustes a reglas de negocio y API (Issue #9)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** cerrar los vacíos detectados en la verificación inicial y en la spec de arquitectura.
- **Prompt (resumen):** "Seguir con los cambios" (PR 2 de la fase 2).
- **Resultado del agente:** en `business-rules.md`: convención `test_<id>_` para que RN-05.8 sea determinista, mutante detectado también por tiempo agotado, mutación no medible con 0 mutantes (condición 11) y RN-10 para el fallo del planificador o del implementador. En `api.md`: formato `{codigo, pruebas}` del implementador, mutación nula en el ejecutor y contrato del cliente de IA (`consultar`, `ErrorClienteIA`, tiempo límite de 120 s).
- **Revisión humana:** Samuel trajo una propuesta para el caso de 0 mutantes (revisión humana y valor nulo); el agente la analizó y ajustó la ubicación (condición 11, sin renumerar) y una contradicción entre RN-03 y D5. Samuel aprobó RN-10 y pidió que las pruebas validen también las rutas de error, no solo el flujo feliz.
- **Evidencia:** PR de este issue.

### 2026-12-08 — Cierre de las specs (Issue #11)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** escribir las specs que faltaban para cerrar la fase 2.
- **Prompt (resumen):** "Juntemos lo que falta en un PR."
- **Resultado del agente:** `data-model.md` (tablas `ejecuciones` y `decisiones_humanas`, con nulos explícitos), `acceptance-criteria.md` (AC01–AC34, cada uno con su archivo de prueba, incluidas las rutas de error), `ai-log.md` (política del log) y el recorte de `docs/01`, que repetía el outcome.
- **Revisión humana:** Samuel pidió no alargar la planificación y juntar las tres piezas en un solo PR. Su pedido de validar las rutas de error, no solo el flujo feliz, quedó como criterios propios (AC08, AC09, AC18, AC20, AC21, AC24, AC27).
- **Evidencia:** PR de este issue.

### 2026-12-08 — Especificación tarifa-envio y pruebas ocultas (Issue #13)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** escribir la primera especificación del catálogo y sus pruebas ocultas.
- **Prompt (resumen):** "Vamos con la 2" (el agente escribe el borrador de las pruebas ocultas y Samuel las revisa y aprueba).
- **Resultado del agente:** `catalogo/tarifa-envio.json` con 8 criterios (tramos inclusivos, kilo adicional redondeado hacia arriba, ITBMS con redondeo mitad hacia arriba, `Decimal`, rechazo de NaN y de booleanos) y 17 pruebas ocultas, cada una ligada a su AC. Comprobó las pruebas contra una solución correcta (17 de 17 pasan) y contra una con errores típicos (6 fallan). Señaló que la trampa de NaN probablemente no atrape a la IA, porque `math.ceil(nan)` lanza `ValueError` por casualidad.
- **Revisión humana:** Samuel aportó un análisis externo con el principio que guía el catálogo: cada trampa debe estar escrita en la especificación, nunca omitida. El agente lo verificó en Python y corrigió un ejemplo (`"1.².0"` no es trampa porque `int("²")` falla; sí lo es `"1.١.0"`) y agregó que cada trampa sea un criterio propio para que actúe RN-05.8. Se acordó no forzar trampas: si la comparación sale pareja, es un resultado válido. Samuel ejecutó las pruebas contra las dos soluciones y las aprobó; en el camino aprendió a diagnosticar un error de rutas relativas en PowerShell.
- **Evidencia:** PR de este issue; salida de `unittest` (OK y `FAILED (failures=5, errors=1)`).

### 2026-12-08 — Especificación comparar-versiones y pruebas ocultas (Issue #15)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** escribir la segunda especificación del catálogo y sus pruebas ocultas.
- **Prompt (resumen):** "Sigamos con tu recomendación" (ceros a la izquierda inválidos, como en SemVer).
- **Resultado del agente:** `catalogo/comparar-versiones.json` con 7 criterios (comparación numérica, tres segmentos, solo dígitos ASCII, sin espacios ni saltos de línea, sin ceros a la izquierda, `TypeError` con argumentos que no son texto) y 11 pruebas ocultas ligadas a su AC. Las comprobó contra tres soluciones: la correcta (11 de 11 pasan), una "cuidadosa" con `isdigit()` (fallan 4 casos: dígitos Unicode y ceros a la izquierda) y una ingenua con `split` + `int()` (fallan 14 casos). Detectó que `unittest` cuenta cada `subTest` fallido por separado, así que el ejecutor deberá contar pruebas fallidas y no casos (pendiente para la fase 4).
- **Revisión humana:** Samuel eligió que los ceros a la izquierda sean inválidos, ejecutó las pruebas contra las tres soluciones con los mismos resultados y las aprobó.
- **Evidencia:** PR de este issue; salidas de `unittest` (`OK`, `FAILED (failures=4)`, `FAILED (failures=12, errors=2)`).

### 2026-12-08 — Especificación validar-fecha y pruebas ocultas (Issue #17)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** escribir la tercera especificación del catálogo y sus pruebas ocultas.
- **Prompt (resumen):** "Vamos a hacer la A ahora" (completar el catálogo antes de pasar al núcleo).
- **Resultado del agente:** antes de escribir, comprobó en Python 3.12 qué aceptan `date.fromisoformat`, `strptime` y una expresión regular con `\d` y `$`. Encontró una trampa que no estaba prevista: `fromisoformat` acepta la notación de semana ISO (`"2026-W02-1"`). Escribió `catalogo/validar-fecha.json` con 7 criterios (formato exacto, dígitos ASCII, sin espacios ni saltos de línea, fecha existente, año 0001–9999, `TypeError`) y 12 pruebas ocultas. Las comprobó contra cuatro soluciones: la correcta (12 de 12 pasan) y tres naturales, cada una con una trampa distinta: `fromisoformat` (3 fallos), `strptime` (4) y expresión regular (3). Los bisiestos quedaron como casos de control, porque `datetime` los resuelve solo.
- **Revisión humana:** Samuel decidió completar el catálogo antes de la fase 4, aunque el agente recomendaba avanzar al núcleo, porque había tiempo en el día. Ejecutó las pruebas contra las cuatro soluciones con los mismos resultados y las aprobó.
- **Evidencia:** PR de este issue; salidas de `unittest`.

### 2026-12-08 — Control de calidad determinista (Issue #19)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar la pieza 1 de la fase 4: `nucleo/control_calidad.py`.
- **Prompt (resumen):** "Me gusta el diseño; continúa."
- **Resultado del agente:** propuso el orden de la fase 4 (primero lo que no usa IA, al final el orquestador) y el diseño del control de calidad: una función pura que evalúa las 11 reglas de RN-05 con tres estados (cumple, no cumple, no aplica) y decide por orden. RN-05.8 se comprueba leyendo los nombres de las pruebas con `ast`, sin ejecutarlas. Ajustó `api.md` §5 para que `error` distinga `carga` de `tiempo`. Escribió 16 pruebas (AC01–AC12, con los límites exactos) y comprobó que detectan errores introducidos a propósito en los umbrales y en el prefijo `test_<id>_`.
- **Revisión humana:** Samuel aprobó el orden y decidió adelantar el mutador a la fase 4, después del ejecutor, para ver veredictos completos desde la primera corrida real. Propuso que la web muestre qué agente está trabajando; se acordó que el orquestador avise cada etapa con una función opcional y se definirá en la pieza 6.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 17 pruebas, OK.

### 2026-12-08 — Ejecutor de pruebas en el sandbox (Issue #21)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar la pieza 2 de la fase 4: ejecutar el código generado y sus pruebas en el sandbox.
- **Prompt (resumen):** "Apruebo el diseño, adelante."
- **Resultado del agente:** `nucleo/ejecutor.py` crea una subcarpeta nueva en el sandbox (fuera del repo; se niega si la ruta queda dentro), escribe el módulo y las pruebas, ejecuta un comando fijo bajo `coverage` con tiempo límite de 30 s y borra la subcarpeta al terminar. `nucleo/corredor_pruebas.py` ejecuta `unittest` y escribe el resultado en un JSON: cuenta pruebas fallidas y no casos de `subTest`, y distingue `carga` de fallo de prueba. 10 pruebas nuevas (AC19–AC21). Prueba de integración con las pruebas ocultas reales y las soluciones de ejemplo: los conteos coinciden con lo esperado y el problema de "14 fallidas de 11" quedó resuelto (ahora 5 de 11).
- **Revisión humana:** Samuel aprobó el diseño, el límite de 30 s y el borrado de la subcarpeta. El agente explicó que el sandbox es una carpeta con tiempo límite, no un contenedor; el aislamiento real (Docker) queda como trabajo futuro.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 27 pruebas, OK.

### 2026-12-08 — Mutador para pruebas de mutación (Issue #23)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar la pieza 2b de la fase 4: `nucleo/mutador.py` (D5).
- **Prompt (resumen):** "Apruebo el diseño con los agregados, adelante."
- **Resultado del agente:** el mutador lee el código con `ast`, crea un mutante por cada operador de la tabla D5 (uno a la vez, en orden determinista) y ejecuta las pruebas contra cada uno, sin cobertura y con 10 s de límite. Avisa el progreso mutante por mutante y devuelve los sobrevivientes. Se agregó al ejecutor la opción de omitir la cobertura: medido antes y después, bajó de 1.12 s a 0.23 s por ejecución. 12 pruebas nuevas (AC22–AC24). Con la solución correcta de la tarifa y sus pruebas ocultas: 9 de 10 mutantes detectados (90%) en 2.4 s; el sobreviviente (`<= 20` → `< 20`) es un mutante equivalente, porque con 20 kg ambas ramas dan 12.00: la limitación conocida de D5.
- **Revisión humana:** Samuel preguntó si el mutador haría lento el sistema y si para eso era el tiempo límite. El agente aclaró que el límite es una red de seguridad contra ciclos infinitos, no una optimización. Para que el usuario no vea una pantalla que carga sin información, Samuel aprobó el aviso de progreso por mutante y omitir la cobertura en los mutantes.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 39 pruebas, OK.

### 2026-12-08 — Base de datos, métricas y servidor MCP (Issue #25)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar las piezas 3 y 4 de la fase 4 en un solo PR.
- **Prompt (resumen):** "Adelante con los cambios en un solo PR; primero hazlo, lo vemos y luego se sube."
- **Resultado del agente:** `nucleo/base_datos.py` (solo guarda y lee: llaves foráneas activas, `UNIQUE` en la decisión, `CHECK` en los valores válidos y una conexión por operación), `nucleo/metricas.py` (defectos escapados, revisión humana, tiempos y ejecuciones fallidas aparte, según RN-08 y RN-10), `mcp_server/servidor.py` (valida el catálogo al iniciar y busca el `id` dentro del contenido, nunca como ruta) y `mcp_server/cliente.py` (funciones normales que lanzan el servidor por stdio). AC33 pasa a `tests/test_metricas.py` en `acceptance-criteria.md`. 26 pruebas nuevas.
- **Revisión humana:** Samuel aportó una revisión externa del diseño con seis ajustes. El agente los evaluó contra las specs y los aceptó todos: llaves foráneas en cada conexión, `UNIQUE` (que ya pedía `data-model.md`), una conexión por operación (Streamlit usa varios hilos), métricas en su propio módulo (ya previsto en `architecture.md`), validación del catálogo y pruebas sin fijar la cantidad de especificaciones. El respaldo de la base de datos para la demo queda para la fase 7.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 65 pruebas, OK.

### 2026-12-09 — Cliente de IA, agentes y skills (Issue #27)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar la pieza 5 de la fase 4: la parte del núcleo que llama a Claude.
- **Prompt (resumen):** "Sí, adelante, hazlo y me lo muestras."
- **Resultado del agente:** antes de programar, comprobó con una llamada real que `--system-prompt` y `--json-schema` funcionan junto con `--safe-mode --tools ""` (rol aplicado, esquema validado, `CLAUDE.md` trampa ignorado). Escribió `agentes/cliente_llm.py`, los tres agentes, `skills/implementador.md` y `skills/revisor.md`, y 29 pruebas que simulan a Claude (AC13–AC18). Prueba real con la tarifa por todo el núcleo, a mano: planificador, implementador (67 líneas de código y 32 pruebas), ejecutor (32/32, cobertura 100%), mutación (10/11 = 90.9%), revisor (`cumple`, 1 llamada) y control de calidad: **aceptado** en 58 s. Las 17 pruebas ocultas pasaron: Sonnet resolvió todas las trampas de la tarifa (redondeo mitad hacia arriba, booleanos, NaN). El revisor identificó solo que el mutante sobreviviente es equivalente.
- **Revisión humana:** Samuel preguntó por qué solo el revisor tenía skill y señaló que la calidad también es código bien escrito. Se agregó el skill del implementador con convenciones PEP 8; el estilo se pide y se observa, pero no bloquea el veredicto. Una revisión externa aportó ajustes que se aceptaron: el revisor no debe inflar la revisión humana (`dudoso` solo si algo no se puede verificar), instrucciones idénticas en los dos modos (garantizado porque `implementar()` no recibe el modo), documentar la limitación de la trazabilidad por nombre y verificar la combinación de opciones de `claude -p`. Samuel pidió que cada commit lleve sus propias pruebas para que el historial quede en verde paso a paso.
- **Errores de la IA detectados en la prueba real:** Samuel revisó los archivos generados y aportó otra revisión externa. El plan del planificador tenía errores: afirmó que el caso 0.245 → 0.25 no ocurre (sí ocurre), propuso 1.015 → 1.02 como caso para comprobar el redondeo (no sirve: da 1.02 con los dos tipos de redondeo) y planificó pruebas con pytest. No afectaron el resultado porque el implementador escribió sus propias pruebas con unittest y el veredicto depende de mediciones, no del plan. Se corrigió: el planificador pide unittest de forma explícita y el revisor deja `problemas` vacío si no hay observaciones reales (había escrito "No hay problemas de convenciones").
- **Limitación de la mutación (D5), caso real:** el mutante sobreviviente `elif peso_kg <= 20` → `< 20` es equivalente: con 20 kg da 12.00 por los dos caminos, así que ninguna prueba puede detectarlo. Por eso la mutación fue 90.9 % y no 100 %, y por eso el umbral no exige 100 %.
- **Error del agente de desarrollo:** las especificaciones del catálogo repiten valores de las pruebas ocultas (por ejemplo 20.1 y 21.2 en la tarifa). Se corrige en el siguiente PR cambiando los ejemplos sin quitar las reglas.
- **Evidencia:** PR de este issue (4 commits); `python -m unittest discover -s tests` → 94 pruebas, OK.

### 2026-12-09 — Ejemplos del catálogo sin valores de las pruebas ocultas (Issue #29)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** corregir el error registrado en el #27: las especificaciones del catálogo repetían valores de las pruebas ocultas.
- **Prompt (resumen):** "Sí, apruebo los reemplazos, adelante y me lo muestras."
- **Resultado del agente:** cambió los valores de ejemplo de los criterios y de `ejemplos` en las tres especificaciones; las reglas y sus trampas siguen escritas igual (por ejemplo, el redondeo ahora se ilustra con 2.065 → 2.07, que también distingue la mitad hacia arriba del redondeo de Python). Las pruebas ocultas no cambiaron. Quedan tres coincidencias neutras: `3.75` (la única salida posible del primer tramo) y las versiones `1.0.0` y `2.0.0`, que en las pruebas ocultas solo acompañan al valor que se prueba.
- **Revisión humana:** Samuel aprobó cada reemplazo antes de aplicarlo.
- **Evidencia:** PR de este issue; script que cruza los valores de las especificaciones con los literales de las pruebas ocultas; los ejemplos dan lo indicado con las soluciones de referencia; pruebas ocultas contra las referencias: 17, 11 y 12 OK; `python -m unittest discover -s tests` → 94 pruebas, OK.

### 2026-12-09 — Orquestador (Issue #31)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** programar la pieza 6 de la fase 4: el orquestador que une MCP, agentes, ejecutor, mutador, control de calidad, pruebas ocultas y base de datos.
- **Prompt (resumen):** "Sí, apruebo el diseño con los agregados, adelante."
- **Resultado del agente:** primero la spec (rechazo seguro en RN-05, qué mide el tiempo total y cómo cuentan las pruebas ocultas en RN-08, `api.md` §7, columna de mutantes sobrevivientes, AC35–AC39). Luego `rechazo_seguro()` en el control de calidad, con las reglas 5, 9, 10 y 11 sin motivos falsos. Después `nucleo/orquestador.py`: una sola función `ejecutar(id, modo, al_avanzar)` para los dos modos, aviso de cada etapa para la interfaz y uso por consola. 14 pruebas del orquestador con los agentes simulados y el ejecutor real; se inyectaron tres fallos a propósito y cada uno lo detectó una prueba.
- **Revisión humana:** Samuel aportó una revisión externa del diseño. Se aceptó saltar también al revisor cuando ya hay rechazo seguro y documentar que la duración no incluye la revisión humana. Dos puntos ya estaban resueltos y solo se documentaron: los errores de las pruebas ocultas ya contaban como fallos, y la carpeta nueva por ejecución ya evitaba el riesgo del caché `.pyc` y las ejecuciones simultáneas.
- **Corrida real:** tarifa con controles → **rechazado**: 1 de 33 pruebas del implementador falló, aunque el código pasó las 17 pruebas ocultas. La prueba estaba mal (esperaba precios distintos para 20.3 kg y 21 kg, y los dos cobran 1 kilo adicional). El rechazo seguro evitó la mutación y el revisor (2 llamadas, 43.8 s). Sin controles → aceptado, 0 de 17 ocultas fallidas (45.7 s).
- **Ajustes tras la corrida real:** para encontrar la prueba que falló hubo que volver a correr el código a mano, porque no se guardaba la salida. Una segunda revisión externa propuso dos ajustes y se aceptaron, en un commit nuevo para no reescribir el historial: la columna `salida_pruebas` (los últimos 10 000 caracteres) y la métrica **rechazo de código correcto** en RN-08, que muestra el costo de los controles junto a su beneficio. La regla que rechaza ante una prueba fallida no se cambió: es conservadora y determinista, y ahora su costo queda medido.
- **Pendiente:** la comparación final necesita varias corridas por especificación y por modo (por ejemplo, 3 × 2 × 3 = 18), porque la IA no responde igual cada vez. Se hará por consola con el sistema terminado.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 116 pruebas, OK.

### 2026-12-09 — Interfaz en Streamlit (Issue #33)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** fase 5: el sitio web sobre el núcleo, con el aviso de qué agente está trabajando y la revisión humana.
- **Prompt (resumen):** "Sí, vamos así, adelante con el diseño; lo del botón, el cómo se hace no es importante, solo quiero que funcione."
- **Resultado del agente:** spec primero (D6 y AC42–AC46). Tres páginas con navegación arriba (Ejecutar, Historial, Comparación), un componente de detalle compartido con la revisión humana, y el tema claro y oscuro en `.streamlit/config.toml` con la paleta que eligió Samuel (verde esmeralda, menta, amarillo y lavanda), con el contraste comprobado. El avance usa `al_avanzar` del orquestador; la mutación actualiza una sola línea. 8 pruebas con `AppTest`, sin navegador.
- **Revisión humana:** Samuel propuso CSS propio y un botón de tema arriba. El agente explicó que Python no puede cambiar el tema de Streamlit y que repintar todo con CSS sería frágil; se acordó un tema propio con poco CSS. Samuel pidió que el botón funcionara: se hizo con JavaScript, escribiendo la misma preferencia que el menú de Streamlit.
- **Correcciones durante el trabajo:** el esmeralda de la referencia con texto blanco daba un contraste de 3.0:1; los botones usan `#15805A` (4.9:1). El registro de Streamlit mostró que enviaba estadísticas de uso y escuchaba en toda la red; se limitó a `localhost` y se desactivaron las estadísticas.
- **Verificación en navegador:** Chrome sin interfaz, manejado por su protocolo de depuración: el botón cambia y conserva el tema entre páginas, y una ejecución real desde la web (`comparar-versiones`, con controles) mostró el avance en vivo y terminó **aceptada** (38/38 pruebas, cobertura y mutación 100 %, 0 de 11 pruebas ocultas fallidas, 54 s).
- **Segunda ronda, tras la revisión de Samuel en el navegador:** Samuel señaló que la página se recargaba al cambiar el tema, que sobraba "Automático", que el encabezado quedaba debajo de las pestañas, que el subtítulo, la línea de pruebas ocultas y "Llamadas al modelo" no le decían nada al usuario, que el historial crecía sin límite y que las etapas eran un desplegable. Aportó además una revisión externa; se aceptó lo que coincidía con el código y se corrigieron dos afirmaciones: un `st.toggle` de Python no puede cambiar el tema (es del navegador), y la base de datos con el rechazo falso de la tarifa se borró, no se renombró. Cambios (spec primero, D6 y AC47–AC48): banda arriba del todo con un switch de sol y luna que cambia el tema **sin recargar** (llama a la función interna de Streamlit, con la recarga como respaldo), submenú propio debajo, descripción para el usuario, barra de progreso con la lista de etapas (incluidas las que no hicieron falta), "Consultas a la IA" con ayuda, historial con filtros y altura fija, pruebas ocultas explicadas solo en el historial, y una Comparación que explica qué mide, abre con una conclusión calculada, muestra una tabla por especificación, lista las ejecuciones a revisar y avisa si las corridas están desbalanceadas.
- **Error del agente de desarrollo:** la D6 anterior decía que el menú de Streamlit servía de respaldo para el tema, pero con `toolbarMode="minimal"` ese menú no aparece; se corrigió la spec.
- **Decisión de alcance:** Samuel esperaba poder pedir una función escribiéndola. Se acordó un modo libre (formulario más un asistente que propone la especificación y Samuel aprueba), en un issue aparte; las peticiones libres no tienen pruebas ocultas y quedan fuera de la comparación.
- **Evidencia:** PR de este issue; segunda ejecución real desde la web (`comparar-versiones`, con controles): la barra avanzó por las 9 etapas y terminó **aceptada** (43/43 pruebas, cobertura y mutación 100 %, 61 s); `python -m unittest discover -s tests` → 130 pruebas, OK.

### 2026-12-13 — Modo libre: formulario y asistente de especificaciones (Issue #35)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** que la persona pueda pedir una función propia y no solo elegir una de las 3 del catálogo.
- **Prompt (resumen):** "Formulario más asistente" y "Ok, adelante; me dices antes de hacer el commit".
- **Contexto de la decisión:** al ver la web, Samuel esperaba "le doy un prompt y me da una función" y no una lista fija. Se aclaró que el sistema genera código nuevo en cada ejecución y que el catálogo existe porque la comparación necesita pruebas ocultas escritas de antemano. Se acordó agregar un modo libre sin tocar el catálogo. El agente había descartado antes que una IA escribiera la especificación ("se calificaría su propia tarea"); se resolvió porque el asistente solo propone, Samuel aprueba cada regla y el veredicto sigue siendo del control determinista.
- **Resultado del agente:** spec primero (D7, RN-11, `api.md` §9 y §10, AC49–AC62, alcance en `docs/01` y `outcome.md`). Después, en dos commits: (1) `nucleo/solicitudes.py` (validación sin IA y guardado como `libre-NNN`), el servidor MCP que sirve las peticiones libres sin listarlas, la comparación que las excluye y la página Generar con el formulario, reglas con casilla, "Generar de nuevo" y "Ajustar la especificación"; (2) `agentes/asistente.py`, que propone la especificación desde una frase y marca los valores que supuso. La página Ejecutar pasó a llamarse Experimento y la barra de progreso quedó en un módulo compartido.
- **Decisiones de seguridad:** el módulo de una petición libre lleva siempre un número (`json_005.py`, nunca `json.py`), porque un módulo con el nombre exacto de la función podría tapar la biblioteca estándar dentro del sandbox. El nombre sale de la firma ya validada con `ast` y se reduce a `[a-z0-9_]`, así que el texto de la persona no puede armar una ruta de archivo (en la primera versión el módulo era `libre_NNN.py`; ver la revisión). El servidor MCP sigue siendo de solo lectura: la aplicación escribe en `solicitudes/` (fuera de git).
- **Error detectado al programar:** Streamlit borra el valor de un campo que no se dibuja en una pasada, así que "Ajustar la especificación" habría vuelto a un formulario vacío; se guarda una copia del formulario al aprobar y se restaura al ajustar, con su prueba.
- **Comparación final (paso 3 del plan):** la base anterior se renombró a `quality_gate_antes_de_comparar.db` (no se borró). Las 18 corridas (3 especificaciones × 2 modos × 3) corrieron por consola, intercaladas: **18 aceptadas, 0 defectos escapados en los dos modos, 0 rechazos de código correcto**. Con controles tardaron en promedio 54.3 s frente a 42.1 s sin controles (+29 %) y usaron 3 consultas a la IA frente a 2 (+50 %). Con especificaciones precisas, el modelo no dejó escapar defectos; el valor de los controles queda en la evidencia (cobertura, mutación y criterios cubiertos) y su costo está medido.
- **Verificación real en el navegador:** el asistente propuso la especificación de "una función que calcule el costo de un envío según el peso" en 9 s, con 10 reglas y 8 valores supuestos marcados; al aprobarla, la ejecución terminó **aceptada** (26/26 pruebas, cobertura 100 %, mutación 85.7 %, 43 s).
- **Revisión de Samuel antes del merge:** preguntó por qué las peticiones libres no tienen pruebas ocultas y si fijarlas de antemano era trampa. Se explicó que fijarlas antes, escritas por una persona y nunca vistas por los agentes, es lo que evita la trampa, y que si las escribiera la IA compartirían sus mismos errores. Señaló además que el historial mostraba `libre-001` y no el nombre de la función. Al revisarlo apareció un problema mayor: la base no guardaba qué se pidió en una petición libre, solo su identificador. Se agregó la columna `especificacion` con una copia de la especificación de cada ejecución (AC63–AC65); una base anterior la recibe vacía sin perder datos, comprobado con copia de respaldo sobre las dos bases reales (20 y 12 ejecuciones, mismos totales antes y después). Su idea de comparar en Generar una instrucción simple contra el flujo completo se descartó: mezclaría dos diferencias a la vez (estructura y controles), no se podría medir sin pruebas ocultas, y el modo sin controles del Experimento ya representa "aceptar lo que dice la IA".
- **Malentendido sobre los nombres:** el agente interpretó "el nombre de la función" como una columna más en el Historial, cuando Samuel pedía que el identificador y el archivo se llamaran como la función, igual que en el catálogo. Se acordó el formato `es-mayor-de-edad-005-libre` y `es_mayor_de_edad_005.py`: tildes convertidas, largo máximo de 40 caracteres y una sola numeración que sigue a las 4 peticiones anteriores (`libre-001`…`libre-004`), que se conservan como están. Una petición se reconoce como libre por `libre-` al inicio o `-libre` al final, y el catálogo rechaza esos identificadores para que nunca se confundan. A pedido de Samuel también se explicó en la interfaz: una descripción breve en el Historial, una línea en "Cómo leer esta comparación", el identificador guardado visible en Generar y "Nueva petición" también arriba del resultado (AC66). Los textos con "tú" pasaron a un tono impersonal, como el de un sistema.
- **Error detectado al probar en el navegador:** tras cambiar `nucleo/` con Streamlit encendido, la página mostró `TypeError: string indices must be integers`. Streamlit recarga solo lo que está en `app/`: la página nueva esperaba un diccionario y el módulo viejo aún en memoria devolvía texto. Se resolvió reiniciando el servidor; no era un error del código.
- **Error encontrado por Samuel al probar:** una petición quedó guardada dos veces (`contar-letra-005-libre` y `-006-`), y la 5 no llegó a la base. Mientras corre la ejecución, Streamlit deja a la vista el formulario anterior, atenuado pero clicable; un segundo "Aprobar y generar" cortó la ejecución en curso y guardó otra solicitud. Arreglo (AC67): aprobar o generar de nuevo no hace nada si ya hay una ejecución en curso, y el formulario se quita de la pantalla al empezar. El primer intento (reemplazar un contenedor por otro) no lo quitaba: Samuel volvió a ver el formulario atenuado. Se reprodujo con una app mínima en Chrome sin interfaz: un contenedor nuevo conserva el contenido anterior (4 campos y el botón seguían ahí) y un elemento vacío en su lugar sí lo quita (0 campos). En la misma prueba, la ejecución 6 fue rechazada con código correcto: la regla AC06 que propuso el asistente decía que «está esta» tiene 3 letras «a» sin tilde, y tiene 1. La prueba siguió la regla y el control rechazó; muestra por qué cada regla se revisa antes de aprobar.
- **Primera revisión humana real (ejecución 24, `ordenar_palabras`):** 32/32 pruebas y cobertura del 100 %, pero el código (`sorted(palabras, key=str.lower)`) no tenía operadores que alterar: 0 mutantes, mutación no medible y revisión humana (RN-05.11), como manda la regla. Samuel encontró el motivo ambiguo, porque no decía qué revisar. Se reescribió el motivo, la página indica que hay que revisar en la pestaña Pruebas que cada regla tenga una prueba con un resultado concreto, y el campo "Quién decide" explica qué ingresar (AC68).
- **Revisión del PR con /code-review (nivel medio):** 7 hallazgos, verificados en el código antes de presentarlos. Se corrigieron 5: (1) una función que empezara con `test` daba un módulo `test_*.py`, que el sandbox trata como prueba, y el código correcto se habría rechazado; ahora lleva el prefijo `funcion_`; (2) en Experimento, el error de una ejecución seguía en pantalla al elegir otra especificación (regresión del módulo de progreso compartido); (3) la migración de la base podía fallar con «duplicate column name» si dos conexiones la hacían a la vez; (4) el servidor MCP no revisaba la forma de los criterios de una petición libre; (6) en Generar, el avance anunciaba una medición «para la comparación» que no aplica. Quedan como límites conocidos, con un solo usuario: dos aprobaciones simultáneas de funciones distintas podrían recibir el mismo número, y una regla de más de 400 caracteres del asistente obliga a acortarla. Samuel preguntó además cómo se cambia la IA: según D3, solo el modelo de Claude, con la constante `MODELO`. Para que un cambio de modelo no mezcle promedios, la Comparación usa solo las corridas del modelo configurado y avisa cuántas quedan fuera (AC69). Las 18 corridas reales son de Sonnet y no cambian.
- **Evidencia:** PR de este issue (3 commits iniciales, cada uno en verde por sí solo; el del formulario se comprobó aparte: 151 pruebas, OK; más los commits de la revisión); `python -m unittest discover -s tests` → 172 pruebas, OK.

### 2026-12-13 — README del proyecto (Issue #38)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** reemplazar el README de 2 líneas por uno completo, con lo que pide `docs/03-flujo-de-trabajo.md`: qué es, cómo instalar, cómo ejecutar, cómo correr las pruebas, estructura y créditos.
- **Prompt (resumen):** "Modifica el README con la estructura mencionada; en créditos solo voy yo."
- **Resultado del agente:** 12 secciones: problema, flujo y reglas del veredicto, requisitos, instalación, ejecución (páginas y consola), cómo cambiar el modelo de IA, pruebas, resultados de las 18 corridas, seguridad y límites conocidos, estructura, uso de IA y créditos. Cada dato se comprobó contra el código y la base local (promedios, umbrales, operadores de mutación, comando de consola, ubicación del sandbox).
- **Revisión humana:** Samuel pidió explicar cómo se cambia la IA, porque no estaba documentado para quien clone el repositorio; de ahí salió la sección del modelo y el filtro de la Comparación por modelo (PR #37). En créditos figura solo el autor.
- **Corrección del agente:** en la revisión del PR #36 el agente dijo que el repositorio no tenía CI; sí la tiene (GitHub Actions, en verde en los PR #36 y #37). No había esperado a que terminara la ejecución antes de afirmarlo.
- **Evidencia:** PR de este cambio; `python -m unittest discover -s tests` → 172 pruebas, OK.

### 2026-12-13 — Historial de cambios (Issue #40)
- **Agente/herramienta:** Claude Code (VS Code)
- **Objetivo:** agregar el historial de cambios que piden los entregables; `docs/01` lo remitía al historial de commits y PRs, que no es un archivo entregable.
- **Prompt (resumen):** "Necesito un CHANGELOG; todos los cambios están en el AI-LOG y creo que se podría utilizar."
- **Resultado del agente:** explicó que el AI-LOG sirve como fuente, pero no como reemplazo: uno cuenta cómo se usó la IA y el otro qué cambió en el proyecto. Armó `CHANGELOG.md` con los 20 PR fusionados (#2 a #39), por etapas y con las fechas del AI-LOG, sin inventar versiones, porque el repositorio no tiene etiquetas. Lo enlazó desde `docs/01`, el README y `architecture.md` §6, y lo agregó a la prueba de documentos obligatorios.
- **Revisión humana:** Samuel aprobó el formato por etapas antes de que se escribiera.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 172 pruebas, OK.

### 2026-12-13 — Diagrama de arquitectura v2 (Issue #42)
- **Agente/herramienta:** Claude Code (VS Code) para revisar; el diagrama lo hizo Samuel en draw.io.
- **Objetivo:** publicar la v2 del diagrama, que pedía la decisión D7 (asistente y solicitudes libres).
- **Prompt (resumen):** "Revisa el diagrama 2, sin hacer cambios"; luego "crea el issue y sube el diagrama v2 con su PR".
- **Resultado del agente:** comparó el diagrama con el código. El orden de los pasos 4 a 9 coincide con el orquestador. Lo que omite el modo sin controles (pasos 6 a 8) también coincide. Los skills son solo del implementador y del revisor, y el asistente lo llama la página Generar. Señaló detalles de forma: la leyenda del gris, la etiqueta de GitHub y la flecha 7, que cruzaba otras. Samuel los corrigió en una segunda versión. La sugerencia de mostrar la decisión humana en la flecha 1 quedó a su criterio. Después, el agente actualizó `architecture.md` §1 para mostrar la v2, conservar la v1 como historial y describir qué cambió.
- **Revisión humana:** Samuel diseñó el diagrama y decidió qué observaciones aplicar.
- **Evidencia:** PR de este issue; `python -m unittest discover -s tests` → 172 pruebas, OK.

# Criterios de aceptación de la herramienta

Qué debe cumplir la herramienta para darla por terminada. Cada criterio apunta a la prueba que lo verifica (trazabilidad).

**No confundir** con los criterios de cada especificación del catálogo: aquellos viven en `catalogo/*.json`, describen la función que generan los agentes y también se numeran AC01, AC02… dentro de cada especificación.

**Rutas de error:** cada falla definida en las reglas de negocio tiene su propio criterio, no solo el flujo feliz. Las pruebas no llaman a Claude: simulan sus respuestas a través del cliente de IA (`architecture.md` D4), así que corren en el CI.

Los nombres de los archivos de prueba son los previstos; si cambian al programar, se actualiza esta tabla en el mismo PR.

## Control de calidad — `tests/test_control_calidad.py`

| ID | Criterio | Regla |
|---|---|---|
| AC01 | Si el código no carga (sintaxis o importación), el veredicto es `rechazado` | RN-05.1 |
| AC02 | Si la ejecución excede el tiempo límite, el veredicto es `rechazado` | RN-05.2 |
| AC03 | Si no hay pruebas o alguna falla, el veredicto es `rechazado` | RN-05.3 |
| AC04 | Cobertura < 70% → `rechazado`; 70%–84% → `revision_humana`; ≥ 85% no bloquea (incluye los límites exactos 69.9, 70, 84.9 y 85) | RN-04, RN-05.4 y 6 |
| AC05 | Mutación < 50% → `rechazado`; 50%–69% → `revision_humana`; ≥ 70% no bloquea (incluye los límites exactos) | RN-04, RN-05.5 y 7 |
| AC06 | Un criterio sin prueba `test_<id>_` lleva a `revision_humana`; `test_ac01_x` cubre AC01 pero no AC010 | RN-03, RN-05.8 |
| AC07 | Si el revisor dice `no_cumple` o `dudoso` con métricas aprobadas, el veredicto es `revision_humana` | RN-05.9 |
| AC08 | Si el revisor no dio respuesta válida tras el reintento, el veredicto es `revision_humana` | RN-05.10 |
| AC09 | Con mutación nula, el veredicto es `revision_humana` y no se aplican las reglas 5 ni 7 | RN-03, RN-05.11 |
| AC10 | Con todo aprobado y el revisor en `cumple`, el veredicto es `aceptado` | RN-05 |
| AC11 | Si aplican a la vez un rechazo y una revisión humana, gana el rechazo | RN-05 (orden) |
| AC12 | El veredicto incluye la lista de reglas evaluadas con su resultado | RN-05 |
| AC35 | `rechazo_seguro` detecta las condiciones 1 a 5; con un rechazo seguro, las reglas 9, 10 y 11 dicen "no aplica" en vez de un motivo falso | RN-05 (rechazo seguro) |

## Revisor — `tests/test_revisor.py`

| ID | Criterio | Regla |
|---|---|---|
| AC13 | Una respuesta con el formato de `api.md` sección 4 se acepta | `api.md` §4 |
| AC14 | Se marca inválida si falta un campo, un valor está fuera de lo permitido o falta un criterio | `api.md` §4 |
| AC15 | Ante una respuesta inválida se repite solo la llamada del revisor, una única vez | RN-06 |

## Cliente de IA — `tests/test_cliente_llm.py`

| ID | Criterio | Regla |
|---|---|---|
| AC16 | Toda llamada usa las opciones de aislamiento y el modelo de la constante `MODELO` | D2, D3 |
| AC17 | Con esquema devuelve `structured_output`; sin esquema, el texto | `api.md` §8 |
| AC18 | Lanza `ErrorClienteIA` si el proceso falla, si hay `is_error`, si se excede el tiempo o si falta `structured_output` | `api.md` §8 |

## Ejecutor de pruebas — `tests/test_ejecutor.py`

| ID | Criterio | Regla |
|---|---|---|
| AC19 | Ejecuta las pruebas en el sandbox y devuelve total, fallidas y cobertura | `api.md` §5 |
| AC20 | Corta la ejecución al exceder el tiempo límite e informa el error | RN-09 |
| AC21 | Informa el error si el código no carga | RN-05.1 |

## Mutador — `tests/test_mutador.py`

| ID | Criterio | Regla |
|---|---|---|
| AC22 | Genera un mutante por cada operador de la tabla de D5, cambiando uno a la vez | D5 |
| AC23 | Un mutante cuenta como detectado si una prueba falla o se agota el tiempo | RN-03 |
| AC24 | Sin operadores que mutar, la mutación es nula (no 0 ni 100) | RN-03 |

## Orquestador — `tests/test_orquestador.py`

| ID | Criterio | Regla |
|---|---|---|
| AC25 | En modo con controles recorre el flujo completo y guarda la ejecución | `architecture.md` §3 |
| AC26 | En modo sin controles omite ejecución, revisor y control de calidad, y el veredicto es `aceptado` | RN-08 |
| AC27 | Si falla el planificador o el implementador, guarda estado `error` con el motivo, sin veredicto ni pruebas ocultas | RN-10 |
| AC28 | Las pruebas ocultas se ejecutan tras cada ejecución completada y nunca aparecen en lo que se envía a los agentes | RN-03 |
| AC29 | Registra la decisión humana solo en ejecuciones con `revision_humana` | RN-07 |
| AC36 | Con un rechazo seguro tras las pruebas no ejecuta la mutación ni el revisor; tras la mutación no consulta al revisor | RN-05 (rechazo seguro) |
| AC37 | Si el código no carga con las pruebas ocultas, todas cuentan como fallidas | RN-08 |
| AC38 | Los dos modos llaman al planificador y al implementador con los mismos argumentos | RN-08 |
| AC39 | Informa cada etapa con `al_avanzar` y guarda los mutantes sobrevivientes | `api.md` §7, `data-model.md` |
| AC41 | Guarda la salida de las pruebas del implementador, limitada a los últimos 10 000 caracteres | `data-model.md` |
| AC56 | Una especificación libre se ejecuta con controles y guarda las pruebas ocultas como nulas | RN-08, RN-11 |
| AC64 | Guarda la copia de la especificación usada, en los dos modos y en las ejecuciones con error | `api.md` §7, `data-model.md` |

## Servidor MCP — `tests/test_mcp.py`

| ID | Criterio | Regla |
|---|---|---|
| AC30 | Lista las especificaciones y entrega una por su `id` | `api.md` §2 |
| AC31 | Con un `id` inexistente devuelve error | `api.md` §2 |
| AC52 | Entrega una especificación libre por su `id` sin listarla; ignora los archivos inválidos de `solicitudes/` (también si un criterio no tiene `id` o `descripcion`) y funciona si la carpeta no existe; el catálogo no admite identificadores con forma de petición libre | `api.md` §2, RN-11 |

## Solicitudes libres — `tests/test_solicitudes.py`

| ID | Criterio | Regla |
|---|---|---|
| AC49 | Valida el borrador: firma de una función válida, textos y reglas con el largo permitido, al menos una regla; devuelve todos los errores | RN-11 |
| AC50 | Guarda con `id` `<funcion>-NNN-libre` y módulo `<funcion>_NNN.py` tomados de la firma (tildes convertidas, largo recortado, prefijo `funcion_` si empieza con número o con `test`), número consecutivo que sigue también al formato anterior, criterios AC01… y sin sobrescribir; un borrador inválido lanza `ValueError` | RN-11, `api.md` §9 |
| AC51 | `es_libre` distingue las peticiones libres (`-libre` al final o `libre-` al inicio) del catálogo | `api.md` §9 |

## Asistente — `tests/test_asistente.py`

| ID | Criterio | Regla |
|---|---|---|
| AC53 | Devuelve la propuesta del modelo con sus reglas y valores supuestos, y valida el largo de la idea | `api.md` §10, RN-11 |
| AC54 | Al pedir otra propuesta envía el borrador y el comentario como datos | `api.md` §10 |
| AC55 | Si el cliente de IA falla, lanza `ErrorClienteIA` | `api.md` §10 |

## Base de datos — `tests/test_base_datos.py`

| ID | Criterio | Regla |
|---|---|---|
| AC32 | Guarda y lee una ejecución conservando los nulos | `data-model.md` |
| AC63 | Guarda y lee la copia de la especificación; al abrir una base anterior agrega la columna vacía sin perder datos, aunque otra conexión la agregue al mismo tiempo | `data-model.md` |

## Comparación — `tests/test_metricas.py`

| ID | Criterio | Regla |
|---|---|---|
| AC33 | Cuenta defectos escapados según RN-08 y excluye las ejecuciones con error | RN-08, RN-10 |
| AC40 | Cuenta los rechazos de código correcto según RN-08 | RN-08 |
| AC57 | La comparación no cuenta las ejecuciones de peticiones libres | RN-08, RN-11 |

## Proyecto — `tests/test_estructura.py`

| ID | Criterio | Regla |
|---|---|---|
| AC34 | Existen los documentos y specs obligatorios | `docs/03` |

## Interfaz — `tests/test_interfaz.py`

Con `streamlit.testing` (`AppTest`), sin navegador, con el orquestador y el servidor MCP simulados y una base de datos temporal.

| ID | Criterio | Regla |
|---|---|---|
| AC42 | Cada página carga sin errores | `architecture.md` §2 |
| AC43 | La página Experimento llama al orquestador con la especificación y el modo elegidos y muestra el resultado | `architecture.md` §3 |
| AC44 | El historial lista las ejecuciones guardadas y muestra el detalle de la elegida | RN-07 |
| AC45 | El formulario de revisión humana solo aparece en ejecuciones `revision_humana` sin decisión, y guarda la decisión | RN-07 |
| AC68 | Si la revisión humana se debe a la mutación no medible (RN-05.11), la página indica qué revisar; el campo "Quién decide" explica qué ingresar | RN-05, RN-07 |
| AC46 | La comparación muestra los dos modos con sus métricas | RN-08 |
| AC69 | La comparación usa solo las ejecuciones del modelo configurado; las de otro modelo no entran en las métricas | RN-08 |
| AC70 | En Experimento, al cambiar la especificación o el modo desaparece el resultado o error de la ejecución anterior | D6 |
| AC71 | En una petición libre, el avance no anuncia una medición para la comparación: indica que no hay pruebas ocultas | RN-11 |
| AC47 | El historial filtra por especificación, modo y resultado, y explica las pruebas ocultas en el detalle | RN-03, RN-07 |
| AC48 | La comparación muestra la conclusión con los datos, la tabla por especificación, las corridas problemáticas y avisa si las corridas están desbalanceadas | RN-08 |
| AC58 | En Generar, aprobar guarda la solicitud y llama al orquestador con su `id` y en modo con controles; muestra el avance y el resultado | RN-11 |
| AC59 | Generar no deja aprobar un borrador inválido y muestra los motivos; las reglas se pueden quitar, editar y agregar | RN-11 |
| AC60 | El asistente llena el formulario con su propuesta, marca los valores supuestos y permite pedir otra propuesta con un comentario; si falla, muestra el error y no cambia el formulario | RN-11, `api.md` §10 |
| AC61 | Tras un rechazo o un error aparecen "Generar de nuevo" (misma solicitud) y "Ajustar la especificación" (vuelve al formulario con los datos) | RN-11 |
| AC62 | El historial explica en su descripción qué son los identificadores con «libre» y marca esas ejecuciones como fuera de la comparación | RN-08, RN-11 |
| AC66 | Generar muestra con qué identificador se guardó la petición y, con un resultado en pantalla, ofrece "Nueva petición" también arriba | RN-11 |
| AC67 | Al aprobar, el formulario deja de verse durante la ejecución; un segundo "Aprobar y generar" o "Generar de nuevo" con una ejecución en curso no guarda otra solicitud ni la inicia de nuevo | RN-11 |
| AC65 | El historial muestra el nombre de la función y la especificación de cada ejecución; las ejecuciones sin copia se muestran igual | RN-11, `data-model.md` |

## Verificación manual

Lo visual se verifica a mano en el navegador: el avance de cada etapa en vivo, el aspecto en modo claro y oscuro, el switch de tema sin recargar la página, y el flujo completo con Claude (elegir especificación, ejecutar, ver el resultado y aprobar o rechazar una revisión humana).

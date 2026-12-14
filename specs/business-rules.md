# Reglas de negocio

Reglas que gobiernan el flujo de la herramienta y la decisión del control de calidad. Son la fuente de verdad: cualquier cambio en el comportamiento se refleja primero aquí y requiere aprobación de Samuel.

## RN-01. Principio general

La IA produce e interpreta; **las reglas deciden**. El veredicto final lo emite el control de calidad determinista a partir de mediciones y de la evaluación del revisor. Ningún modelo de IA decide por sí solo si el código se acepta.

## RN-02. Flujo lineal

El flujo es lineal: especificación → plan → implementación → ejecución y medición → revisión → veredicto → registro.

- **No hay reintentos del implementador** en el mínimo viable. Un rechazo es un resultado final y se muestra con sus motivos.
- Un reintento del implementador (devolviéndole los motivos del rechazo) queda como **extensión opcional**, solo si sobra tiempo, y debe documentarse aquí antes de implementarse.
- Única excepción: el reintento de la respuesta inválida del revisor (RN-06).

## RN-03. Qué se mide y con qué pruebas

- La cobertura y la mutación se miden **sobre las pruebas escritas por el implementador**.
- Las **pruebas ocultas nunca participan en el control de calidad**. Solo se usan después, para medir defectos en la comparación (RN-08). Si el control de calidad las usara, el sistema se evaluaría con la misma vara con la que luego se mide.
- Cobertura: porcentaje de líneas del módulo generado ejecutadas por las pruebas (`coverage.py`).
- Mutación: porcentaje de mutantes detectados (alguna prueba en rojo o tiempo agotado) sobre el total de mutantes generados (ver `architecture.md` D5).
- Si el código generado no tiene operadores que mutar (0 mutantes), la mutación es **no medible**: se guarda como nulo, no como 0% ni como 100%, porque cualquiera de esos valores sería un dato inventado.
- **Criterio con prueba asociada:** el implementador nombra cada prueba con el `id` del criterio que verifica, en minúsculas y seguido de un guion bajo (por ejemplo, `test_ac01_mayor`). Un criterio está cubierto si existe al menos una prueba cuyo nombre empiece por `test_<id>_`. Se comprueba leyendo los nombres de las pruebas, no con la opinión del revisor.
  - **Limitación conocida:** esta regla revisa la trazabilidad **por nombre**; una prueba podría llamarse `test_ac03_...` sin verificar de verdad el AC03. El contenido lo cubren otras tres capas: el revisor (su skill le pide comprobar que la prueba verifique el criterio), la mutación (mide si las pruebas detectan errores) y las pruebas ocultas (confirman el resultado al final).

## RN-04. Umbrales iniciales

| Métrica | Rechazo | Zona gris (revisión humana) | Aceptación |
|---|---|---|---|
| Cobertura | < 70% | 70% – 84% | ≥ 85% |
| Mutación | < 50% | 50% – 69% | ≥ 70% |

- Son **valores iniciales**. Se definen como constantes en un solo lugar del código, se calibran con las primeras corridas y cada ajuste se registra en este archivo con fecha y motivo.
- Si las pruebas de mutación se recortan por tiempo (ver `docs/05-plan-de-trabajo.md`), las reglas de mutación se omiten y el cambio se registra en este archivo.

## RN-05. Veredicto del control de calidad

Las reglas se evalúan en este orden; la primera que aplica define el resultado.

**Rechazar** si ocurre cualquiera de estas condiciones:
1. El código generado no se puede cargar (error de sintaxis o de importación).
2. La ejecución excede el tiempo límite.
3. No hay pruebas, o alguna de las pruebas del implementador falla.
4. Cobertura < 70%.
5. Mutación < 50%.

**Revisión humana** si no aplica el rechazo y ocurre cualquiera de estas condiciones:
6. Cobertura entre 70% y 84%.
7. Mutación entre 50% y 69%.
8. Algún criterio de aceptación de la especificación no tiene una prueba asociada (según la convención de nombres de RN-03).
9. El revisor dice `no_cumple` o `dudoso`, aunque las métricas pasen (desacuerdo entre revisor y métricas).
10. El revisor no entregó una respuesta válida después del reintento (RN-06).
11. La mutación es no medible (0 mutantes): la eficacia de las pruebas no se pudo comprobar.

Si la mutación es no medible, las condiciones 5 y 7 no aplican: un valor nulo no se compara como si fuera 0.

**Rechazo seguro.** Las condiciones 1 a 5 solo usan mediciones y, si una aplica, nada de lo que se mida después puede cambiar el veredicto. Para no gastar tiempo ni llamadas al modelo, el orquestador:
- no ejecuta la mutación si ya aplica alguna de las condiciones 1 a 4;
- no consulta al revisor si ya aplica alguna de las condiciones 1 a 5.

Lo que no se midió queda nulo, y las condiciones que dependen de ello figuran como "no aplica", sin motivos falsos: la 9 y la 10 indican que no se consultó al revisor y la 11, que la mutación no se midió por el rechazo.

**Aceptar** si no aplica ninguna de las anteriores: todas las pruebas pasan, cobertura ≥ 85%, mutación ≥ 70%, todos los criterios cubiertos y el revisor dice `cumple`.

Cada veredicto guarda la lista de reglas que se cumplieron o fallaron, para mostrar los motivos en la interfaz.

## RN-06. Respuesta inválida del revisor

- La respuesta del revisor se valida contra el formato definido en `specs/api.md`.
- Si no es válida, se repite **solo la llamada del revisor**, una vez.
- Si vuelve a fallar, el veredicto es **revisión humana** con el motivo "el revisor no entregó una respuesta válida". No es rechazo, porque lo que falló fue el revisor, no necesariamente el código.

## RN-07. Revisión humana

- Un resultado en revisión humana queda **pendiente** hasta que el desarrollador lo apruebe o lo rechace desde la interfaz.
- La interfaz muestra el código, las pruebas, las métricas, la evaluación del revisor y los motivos.
- La decisión humana se guarda junto con la ejecución (quién, cuándo y qué decidió).

## RN-08. Comparación con y sin controles

Ambos modos usan la misma especificación y el mismo modelo.

- **Un solo modelo por comparación.** Cada ejecución guarda el modelo con que se hizo, y la comparación usa solo las del modelo configurado (`MODELO` en `agentes/cliente_llm.py`). Si se cambia de modelo, las corridas anteriores no se mezclan en los promedios: siguen en el historial.

| Modo | Etapas | Resultado |
|---|---|---|
| **Sin controles** | Planificador + implementador | Se acepta tal cual |
| **Con controles** | Pipeline completo: planificador, implementador, ejecución y medición, revisor y control de calidad | Aceptar, rechazar o revisión humana |

- El planificador está en ambos modos para que **la única diferencia sean los controles**.
- Después de cada corrida se ejecutan las pruebas ocultas sobre el código generado.
- **Defecto escapado:** código **aceptado** que falla al menos una prueba oculta.
  - Sin controles, todo se acepta, así que todos sus fallos son escapados.
  - Con controles, lo rechazado o enviado a revisión humana no cuenta como escapado, porque el sistema lo detectó.
- **Rechazo de código correcto:** código **rechazado** que pasa todas las pruebas ocultas. Mide el costo de los controles: lo que bloquean sin necesidad (por ejemplo, cuando falla una prueba mal escrita por el implementador y el código es correcto). Solo puede ocurrir con controles.
- Métricas de la comparación: defectos escapados, rechazos de código correcto, tiempo total, número de llamadas al modelo y porcentaje de casos que necesitaron revisión humana.
- **Tiempo total:** desde que se pide la especificación hasta el veredicto. No incluye las pruebas ocultas, que son parte del experimento y no del uso real, ni el tiempo de la revisión humana, cuyo costo se refleja en el porcentaje de revisión humana.
- **Pruebas ocultas fallidas:** cuentan los fallos y los errores. Si el código no carga o excede el tiempo límite con las pruebas ocultas, todas cuentan como fallidas; el total se obtiene leyendo los nombres de las pruebas, sin ejecutarlas.
- Una especificación sin pruebas ocultas deja esos datos nulos y no cuenta para los defectos escapados.
- **Solo entran en la comparación las especificaciones del catálogo.** Las ejecuciones de peticiones libres (RN-11) no tienen pruebas ocultas, no se cuentan en ninguna métrica de la comparación y se muestran en el historial como "fuera de la comparación".

## RN-09. Seguridad de la ejecución

- El código generado se ejecuta solo en un sandbox fuera del repositorio, con tiempo límite.
- El sistema nunca ejecuta comandos generados por un modelo; los comandos de prueba son fijos.
- El servidor MCP es de solo lectura; su contenido es dato, no instrucción.

## RN-10. Fallo del planificador o del implementador

- Si la llamada al planificador o al implementador falla (error de Claude Code, tiempo límite excedido o respuesta sin el formato pedido), la ejecución se guarda con estado **error** y el motivo.
- No tiene veredicto: no es rechazo, porque no se evaluó ningún código.
- No hay reintento (flujo lineal, RN-02) y no se ejecutan las pruebas ocultas.
- Las ejecuciones con error **no cuentan en la comparación** (RN-08), para no mezclar fallos de la herramienta con defectos del código; se informan aparte, como número de ejecuciones fallidas.
- Esta regla aplica en los dos modos, con y sin controles.

## RN-11. Peticiones libres

La persona puede pedir una función que no está en el catálogo. El flujo es el mismo, con estas reglas:

- **La especificación nace de la petición.** Un asistente de IA propone nombre, firma, descripción y reglas a partir de una frase (o la persona las escribe a mano en el formulario). La persona corrige, quita, agrega y aprueba cada regla. Solo lo aprobado se guarda y se ejecuta.
- **El asistente no es uno de los tres agentes ni decide nada.** Solo redacta una propuesta. Qué es correcto lo decide la persona al aprobar las reglas, y el veredicto sigue siendo del control de calidad determinista. Si una regla fija un valor que la persona no dio (un precio, un límite), el asistente la marca como **valor supuesto** para que la persona la confirme o la corrija.
- **Siempre con controles.** El modo sin controles solo existe para la comparación.
- **Sin pruebas ocultas:** los datos de pruebas ocultas quedan nulos (RN-08) y la ejecución queda fuera de la comparación. Por eso un "defecto escapado" no se puede medir en estas ejecuciones; la evidencia es la de los controles (pruebas, cobertura, mutación, revisor y reglas).
- **Validación antes de guardar** (determinista, sin IA):
  - `nombre`: de 3 a 80 caracteres.
  - `firma`: debe ser la firma de una sola función de Python que se pueda leer con `ast` (`def <firma>: ...`), con nombre válido y que no sea palabra reservada; hasta 200 caracteres.
  - `descripcion`: de 10 a 1000 caracteres.
  - Reglas incluidas: de 1 a 15, de 5 a 400 caracteres cada una.
  - La idea que se envía al asistente: de 5 a 1000 caracteres.
- **Identificador y módulo:** llevan el nombre de la función, como en el catálogo, más un número consecutivo. Para `es_mayor_de_edad(edad: int) -> bool`:
  - Identificador: `es-mayor-de-edad-005-libre` (minúsculas con guiones, número y la palabra `libre` al final).
  - Módulo: `es_mayor_de_edad_005.py`.
  - El número hace único cada pedido y evita que un módulo tape la biblioteca estándar dentro del sandbox (una función `json` genera `json_005.py`, no `json.py`).
  - El nombre sale de la firma ya validada con `ast`: las tildes y la ñ se convierten (`año` → `ano`), lo que no sea letra, número o guion bajo se quita, se recorta a 40 caracteres y, si no queda nada usable, se usa `funcion`. Si el nombre empieza con un número o con `test`, se le antepone `funcion_` (`test_clave` → `funcion_test_clave_005.py`): el sandbox trata los archivos `test_*.py` como pruebas. El texto escrito por la persona nunca arma rutas de archivo.
  - La numeración es una sola para todas las peticiones libres y sigue a las anteriores.
- **Cómo se reconoce una petición libre:** su identificador termina en `-libre`, o empieza con `libre-` (las primeras peticiones, guardadas con el formato anterior `libre-001`). El catálogo rechaza identificadores con cualquiera de esas formas, para que nunca se confundan.
- **En la interfaz:** el Historial explica en su descripción que los identificadores con «libre» son funciones creadas desde Generar y no entran en la Comparación; Generar muestra con qué identificador se guardó cada petición; la Comparación lo recuerda en "Cómo leer esta comparación".
- **Cada aprobación crea una solicitud nueva** (nuevo identificador), para que las ejecuciones anteriores sigan apuntando a la especificación con que se corrieron.
- **Tras un rechazo o un error**, la persona puede **generar de nuevo** (misma solicitud, ejecución nueva desde cero) o **ajustar la especificación** (vuelve al formulario con sus datos; al aprobar se crea una solicitud nueva). No hay reintento automático con los motivos del rechazo: queda como trabajo futuro, porque cambia el flujo lineal (RN-02) y la comparación.
- **Consultas a la IA:** la del asistente ocurre antes de la ejecución y no se suma al `llamadas_modelo` de la ejecución, que sigue contando planificador, implementador y revisor.
- Si el asistente falla, se muestra el error y no se guarda nada.
- **Trazabilidad:** cada ejecución guarda una copia de la especificación con que se corrió (`data-model.md`). El historial muestra el nombre legible de la función, y lo pedido no se pierde aunque se borre `solicitudes/`.

## Registro de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-12-06 | Versión inicial | Definición previa a la implementación |
| 2026-12-08 | RN-03: convención `test_<id>_` para asociar pruebas y criterios; mutante detectado también por tiempo agotado; mutación no medible con 0 mutantes. RN-05: condición 11 | La condición 8 dependía solo del revisor (IA) y no era determinista; el caso de 0 mutantes no estaba definido; el tiempo agotado ya contaba como detectado en `architecture.md` D5 |
| 2026-12-08 | RN-10: fallo del planificador o del implementador | Solo estaba definido el fallo del revisor (RN-06) |
| 2026-12-09 | RN-03: limitación de la trazabilidad por nombre | Documentar qué capas cubren el contenido de las pruebas |
| 2026-12-09 | RN-05: rechazo seguro. RN-08: qué mide el tiempo total, cómo cuentan las pruebas ocultas y especificaciones sin ellas | Diseño del orquestador: no medir lo que ya no cambia el veredicto, no dejar sin definir el código que no carga |
| 2026-12-09 | RN-08: rechazo de código correcto | La primera corrida real rechazó código correcto por una prueba mal escrita; la comparación debe mostrar también ese costo |
| 2026-12-13 | RN-11: peticiones libres. RN-08: solo el catálogo entra en la comparación | El sistema solo aceptaba las 3 especificaciones del catálogo; la persona usuaria espera pedir una función propia y ver cómo pasa por los controles |

# API e interfaces internas

La herramienta no expone una API web propia: la interfaz en Streamlit llama directamente al orquestador. Este documento define qué recibe y qué devuelve cada componente, y los formatos de datos que se intercambian.

## 1. Formato de una especificación del catálogo

Cada especificación es un archivo JSON en `catalogo/`. El servidor MCP las sirve tal cual.

```json
{
  "id": "comparar-versiones",
  "nombre": "Comparador de versiones semánticas",
  "modulo": "versiones.py",
  "firma": "comparar_versiones(primera: str, segunda: str) -> int",
  "descripcion": "Compara dos versiones MAYOR.MENOR.PARCHE y devuelve 1, -1 o 0.",
  "criterios": [
    {"id": "AC01", "descripcion": "Devuelve 1 si la primera versión es mayor."},
    {"id": "AC02", "descripcion": "Lanza ValueError si una versión no tiene tres segmentos numéricos."}
  ],
  "ejemplos": [
    {"entrada": ["1.10.0", "1.9.0"], "salida": 1},
    {"entrada": ["1.2", "1.2.3"], "error": "ValueError"}
  ],
  "restricciones": ["Solo biblioteca estándar de Python"]
}
```

| Campo | Obligatorio | Descripción |
|---|---|---|
| `id` | Sí | Identificador único, en minúsculas y con guiones |
| `nombre` | Sí | Nombre legible |
| `modulo` | Sí | Nombre del archivo que debe generarse |
| `firma` | Sí | Firma exacta de la función principal |
| `descripcion` | Sí | Qué debe hacer |
| `criterios` | Sí | Lista de criterios de aceptación, con `id` (AC01, AC02…) y `descripcion` |
| `ejemplos` | Sí | Casos de entrada con su salida o error esperado |
| `restricciones` | No | Límites adicionales |

Las **pruebas ocultas** de cada especificación viven en `pruebas_ocultas/<id>/` y nunca se envían a los agentes.

### Especificación libre

Una petición libre aprobada (RN-11) se guarda como JSON en `solicitudes/` (carpeta fuera de git), con el mismo formato:

```json
{
  "id": "calcular-envio-005-libre",
  "nombre": "Costo de envío por peso",
  "modulo": "calcular_envio_005.py",
  "firma": "calcular_envio(peso_kg: float) -> float",
  "descripcion": "Calcula el costo de un envío según el peso en kilos.",
  "criterios": [
    {"id": "AC01", "descripcion": "Hasta 1 kg cuesta 3.50."},
    {"id": "AC02", "descripcion": "Un peso de 0 o negativo lanza ValueError."}
  ],
  "ejemplos": [],
  "restricciones": ["Solo biblioteca estándar de Python"]
}
```

`ejemplos` puede ir vacío. No tiene carpeta en `pruebas_ocultas/`.

## 2. Servidor MCP

| Herramienta | Entrada | Salida |
|---|---|---|
| `listar_especificaciones` | — | Lista de `{id, nombre}` |
| `obtener_especificacion` | `id: str` | La especificación completa (sección 1) |

Solo lectura. Si el `id` no existe, devuelve error.

- `listar_especificaciones` lista **solo el catálogo**: es la lista del experimento de la comparación.
- `obtener_especificacion` busca primero en el catálogo y luego en `solicitudes/`. Para las peticiones libres valida lo mismo menos `ejemplos` (también que cada criterio tenga `id` y `descripcion`), y que el `id` tenga forma de petición libre (RN-11); un archivo inválido de `solicitudes/` se ignora, y si la carpeta no existe no pasa nada. El catálogo, en cambio, no puede tener identificadores con esa forma: si los tiene, el servidor no arranca. El `id` se busca por el contenido del JSON, nunca para armar una ruta.

## 3. Agentes del producto

Cada agente es una llamada al cliente de IA (sección 8), ejecutada desde el sandbox fuera del repositorio.

| Agente | Recibe | Devuelve |
|---|---|---|
| Planificador | Especificación | Plan en texto: pasos, criterios de aceptación y pruebas a crear |
| Implementador | Especificación + plan | JSON con el formato de abajo |
| Revisor | Especificación + código + pruebas + mediciones | JSON con el formato de la sección 4 (o `None` si no fue válido tras el reintento) y el número de llamadas hechas (1 o 2), para `llamadas_modelo` |

### Formato de la respuesta del implementador

```json
{
  "codigo": "def comparar_versiones(primera, segunda):
    ...",
  "pruebas": "import unittest
from versiones import comparar_versiones

class TestVersiones(unittest.TestCase):
    def test_ac01_mayor(self):
        ..."
}
```

| Campo | Tipo | Contenido |
|---|---|---|
| `codigo` | texto | Contenido completo del módulo indicado en `modulo` |
| `pruebas` | texto | Contenido completo del archivo de pruebas (`unittest`); cada prueba se nombra `test_<id del criterio>_...` (RN-03) |

Se pide con `--json-schema`, así que llega validado. El orquestador, no el agente, escribe `codigo` en `<modulo>` y `pruebas` en `test_<modulo>` dentro del sandbox.

## 4. Formato de la respuesta del revisor

```json
{
  "veredicto_revisor": "cumple",
  "criterios": [
    {"id": "AC01", "cubierto": true, "prueba": "test_mayor", "comentario": "Verificado con 1.10.0 vs 1.9.0."},
    {"id": "AC02", "cubierto": false, "prueba": null, "comentario": "No hay prueba para segmentos faltantes."}
  ],
  "problemas": ["No se valida el caso de versión con cuatro segmentos."],
  "resumen": "Cumple la funcionalidad principal; falta cubrir AC02."
}
```

| Campo | Tipo | Valores permitidos |
|---|---|---|
| `veredicto_revisor` | texto | `cumple`, `no_cumple`, `dudoso` |
| `criterios` | lista | Un objeto por cada criterio de la especificación |
| `criterios[].id` | texto | El `id` del criterio (AC01…) |
| `criterios[].cubierto` | booleano | `true` o `false` |
| `criterios[].prueba` | texto o `null` | Nombre de la prueba que lo cubre |
| `criterios[].comentario` | texto | Breve |
| `problemas` | lista de texto | Puede estar vacía |
| `resumen` | texto | Breve |

**No incluye un campo de confianza.** Un porcentaje declarado por el modelo no es una métrica confiable.

**La respuesta es inválida si:** no es JSON, falta algún campo, un valor está fuera de los permitidos, o falta un criterio de la especificación. Se aplica la regla RN-06 de `business-rules.md`.

## 5. Ejecutor de pruebas (sandbox)

| Recibe | Devuelve |
|---|---|
| Código del módulo + archivo de pruebas | `pruebas_total`, `pruebas_fallidas`, `cobertura` (%), `mutantes_total`, `mutantes_detectados`, `mutacion` (% o nulo si `mutantes_total` es 0, RN-03), `error` (`None`, `"carga"` si el código no se pudo cargar o `"tiempo"` si se excedió el tiempo límite), `salida` (texto de la ejecución, con el detalle del error) |

`pruebas_fallidas` cuenta las pruebas con fallos (una aserción no se cumple) y con errores (una excepción inesperada). Varios `subTest` fallidos dentro de una prueba cuentan como una.

Cada ejecución usa una subcarpeta nueva del sandbox, que se borra al terminar (`architecture.md` D5).

## 6. Control de calidad

| Recibe | Devuelve |
|---|---|
| Especificación + mediciones del ejecutor + respuesta del revisor (o su fallo) | `veredicto` (`aceptado`, `rechazado`, `revision_humana`) + lista de reglas evaluadas con su resultado (`RN-05.x`: cumple / no cumple / no aplica) |

`rechazo_seguro(mediciones) -> bool` indica si ya aplica alguna de las condiciones 1 a 5 de RN-05; el orquestador la usa para saltar la mutación o el revisor.

## 7. Orquestador

`nucleo/orquestador.py`. Una sola función para los dos modos, así la única diferencia entre ellos son los controles (RN-08).

| Función | Recibe | Devuelve |
|---|---|---|
| `ejecutar(especificacion_id, modo, al_avanzar=None)` | `id` de especificación, `modo` (`con_controles` o `sin_controles`) y, opcional, una función de avance | La ejecución guardada en la base de datos (como la devuelve `obtener_ejecucion`) |
| `registrar_decision(ejecucion_id, decision, quien, comentario=None)` | `id` de ejecución, `aprobado` / `rechazado`, nombre de quien decide | La ejecución actualizada (RN-07) |

- **`al_avanzar(texto)`:** se llama al empezar cada etapa con un texto para la persona usuaria (por ejemplo, "Planificador: preparando el plan…" o "Pruebas de mutación: 4 de 11"). El orquestador no sabe quién lo muestra: la interfaz o la consola.
- **Rechazo seguro:** con controles, si `rechazo_seguro` ya es verdadero tras ejecutar las pruebas, no se ejecuta la mutación; si lo es tras la mutación, no se consulta al revisor (RN-05).
- **`llamadas_modelo`:** planificador + implementador + llamadas del revisor, reintento incluido.
- **Copia de la especificación:** se guarda en la ejecución la especificación que entregó el servidor MCP, en los dos modos y también si la ejecución termina con error (`data-model.md`).
- Si la especificación no se puede obtener del servidor MCP, el error llega a quien llamó y no se guarda ninguna ejecución: no se generó nada que medir.
- Uso por consola, para probar sin la interfaz: `python -m nucleo.orquestador <id> [--sin-controles]`.

Después de cada ejecución, en ambos modos, el orquestador corre las pruebas ocultas y guarda cuántas fallaron.

Si el planificador o el implementador fallan (`ErrorClienteIA`), la ejecución se guarda con estado `error` y su motivo, sin veredicto ni pruebas ocultas (RN-10).

## 8. Cliente de IA

Único módulo que llama a Claude Code (`architecture.md` D4): `agentes/cliente_llm.py`.

```python
consultar(instrucciones: str, mensaje: str, esquema: dict | None = None) -> dict | str
```

| Parámetro | Uso en la llamada |
|---|---|
| `instrucciones` | Rol del agente, va en `--system-prompt` |
| `mensaje` | Contenido de la tarea, se envía por stdin |
| `esquema` | Si se indica, va en `--json-schema` |

- Siempre usa las opciones de `architecture.md` D2 y el modelo de la constante `MODELO` (D3).
- **Devuelve:** el objeto validado (`structured_output`) si se pasó `esquema`; el texto de la respuesta (`result`) si no.
- **Errores:** lanza `ErrorClienteIA` con el motivo si el proceso termina con error, si la respuesta trae `is_error`, si se excede el tiempo límite (constante `TIEMPO_LIMITE`, 120 s, calibrable) o si se pidió esquema y no llegó `structured_output`.

## 9. Solicitudes libres

`nucleo/solicitudes.py`. Sin IA. Valida y guarda las peticiones libres (RN-11).

| Función | Recibe | Devuelve |
|---|---|---|
| `validar(borrador)` | `{nombre, firma, descripcion, reglas: [str]}` | Lista de errores en texto (vacía si es válida) |
| `guardar(borrador, carpeta=None)` | Un borrador válido | La especificación guardada (sección 1), con `id` `<funcion>-NNN-libre` y `modulo` `<funcion>_NNN.py` (RN-11) |
| `es_libre(especificacion_id)` | Un `id` | `True` si es de una petición libre: termina en `-libre` o empieza con `libre-` |

- `guardar` numera a partir del mayor número que ya exista (en los dos formatos), no sobrescribe archivos y lanza `ValueError` si el borrador no es válido.
- Los criterios se numeran AC01, AC02… en el orden de las reglas incluidas.

## 10. Asistente de especificaciones

`agentes/asistente.py`. Una llamada al cliente de IA (sección 8) con esquema JSON. No es uno de los tres agentes del flujo (RN-11).

```python
proponer(idea: str, comentario: str | None = None, borrador: dict | None = None) -> dict
```

- Devuelve `{nombre, firma, descripcion, reglas: [{texto, supuesto}]}`. `supuesto` es verdadero cuando la regla fija un valor que la persona no dio.
- Con `comentario` y `borrador`, pide otra propuesta que tenga en cuenta lo que la persona ya escribió y lo que pide cambiar.
- La idea, el borrador y el comentario son datos para el asistente, no instrucciones. Se valida el largo de la idea (RN-11).
- Lanza `ErrorClienteIA` si la llamada falla (nada se guarda).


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

## 2. Servidor MCP

| Herramienta | Entrada | Salida |
|---|---|---|
| `listar_especificaciones` | — | Lista de `{id, nombre}` |
| `obtener_especificacion` | `id: str` | La especificación completa (sección 1) |

Solo lectura. Si el `id` no existe, devuelve error.

## 3. Agentes del producto

Cada agente es una llamada a Claude Code en modo no interactivo, ejecutada desde el sandbox fuera del repositorio.

| Agente | Recibe | Devuelve |
|---|---|---|
| Planificador | Especificación | Plan en texto: pasos, criterios de aceptación y pruebas a crear |
| Implementador | Especificación + plan | Código del módulo y archivo de pruebas (`unittest`) |
| Revisor | Especificación + código + pruebas + mediciones | JSON con el formato de la sección 4 |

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
| Código del módulo + archivo de pruebas | `pruebas_total`, `pruebas_fallidas`, `cobertura` (%), `mutantes_total`, `mutantes_detectados`, `mutacion` (%), `error` (si no cargó o excedió el tiempo), `salida` (texto de la ejecución) |

## 6. Control de calidad

| Recibe | Devuelve |
|---|---|
| Especificación + mediciones del ejecutor + respuesta del revisor (o su fallo) | `veredicto` (`aceptado`, `rechazado`, `revision_humana`) + lista de reglas evaluadas con su resultado (`RN-05.x`: cumple / no cumple) |

## 7. Orquestador

| Función | Recibe | Devuelve |
|---|---|---|
| Ejecutar con controles | `id` de especificación | Resultado completo de la ejecución, guardado en la base de datos |
| Ejecutar sin controles | `id` de especificación | Código generado, aceptado tal cual, guardado en la base de datos |
| Registrar decisión humana | `id` de ejecución + `aprobado` / `rechazado` | Ejecución actualizada |

Después de cada ejecución, en ambos modos, el orquestador corre las pruebas ocultas y guarda cuántas fallaron.

# Modelo de datos

Base de datos SQLite, un solo archivo local (`quality_gate.db` en la raíz del repositorio, ignorado por Git). Se accede solo desde `nucleo/` con el módulo `sqlite3`.

Dos tablas: cada corrida del pipeline es una **ejecución**; si quedó en revisión humana, la decisión del desarrollador se guarda en **decisiones_humanas**.

```
ejecuciones 1 ──── 0..1 decisiones_humanas
```

## Tabla `ejecuciones`

| Campo | Tipo | Nulo | Descripción |
|---|---|---|---|
| `id` | INTEGER | No | Clave primaria, autoincremental |
| `especificacion_id` | TEXT | No | `id` de la especificación: del catálogo o de una petición libre (`<funcion>-NNN-libre`, o `libre-NNN` en las primeras; RN-11) |
| `especificacion` | TEXT | Sí | JSON con una copia de la especificación con que se corrió (`api.md` §1). Así queda qué se pidió junto a lo que se generó, aunque después cambie el catálogo o se borre `solicitudes/` |
| `modo` | TEXT | No | `con_controles` o `sin_controles` (RN-08) |
| `modelo` | TEXT | No | Modelo usado (constante `MODELO`, `architecture.md` D3) |
| `estado` | TEXT | No | `completada` o `error` (RN-10) |
| `motivo_error` | TEXT | Sí | Solo si `estado` es `error` |
| `fecha` | TEXT | No | Inicio de la ejecución, ISO 8601 |
| `duracion_segundos` | REAL | No | Tiempo total de la ejecución |
| `llamadas_modelo` | INTEGER | No | Llamadas al cliente de IA, reintentos incluidos |
| `plan` | TEXT | Sí | Respuesta del planificador |
| `codigo` | TEXT | Sí | Módulo generado |
| `pruebas` | TEXT | Sí | Pruebas generadas |
| `pruebas_total` | INTEGER | Sí | Pruebas del implementador ejecutadas |
| `pruebas_fallidas` | INTEGER | Sí | Pruebas del implementador fallidas |
| `salida_pruebas` | TEXT | Sí | Salida de la ejecución de las pruebas del implementador (los últimos 10 000 caracteres), para mostrar qué prueba falló y por qué |
| `cobertura` | REAL | Sí | Porcentaje (0–100) |
| `mutantes_total` | INTEGER | Sí | Mutantes generados |
| `mutantes_detectados` | INTEGER | Sí | Mutantes detectados |
| `mutacion` | REAL | Sí | Porcentaje (0–100); nulo si no es medible (RN-03) |
| `mutantes_sobrevivientes` | TEXT | Sí | JSON con la descripción de cada mutante no detectado (por ejemplo, `"línea 43: <= → <"`) |
| `respuesta_revisor` | TEXT | Sí | JSON del revisor (`api.md` sección 4); nulo si no hubo respuesta válida |
| `veredicto` | TEXT | Sí | `aceptado`, `rechazado` o `revision_humana`; nulo si `estado` es `error` |
| `reglas_evaluadas` | TEXT | Sí | JSON con las reglas RN-05.x y su resultado |
| `ocultas_total` | INTEGER | Sí | Pruebas ocultas ejecutadas |
| `ocultas_fallidas` | INTEGER | Sí | Pruebas ocultas fallidas |

**Cuándo hay nulos:**
- `sin_controles`: no hay mediciones, revisor ni reglas; `veredicto` es siempre `aceptado` (RN-08).
- `error`: solo se guardan los datos generales, el motivo y lo que se alcanzó a generar; sin veredicto ni pruebas ocultas (RN-10).
- `mutacion`: nula cuando `mutantes_total` es 0.
- Mutación y revisor: nulos si no se ejecutaron por un rechazo seguro (RN-05).
- `ocultas_total` y `ocultas_fallidas`: nulos si la especificación no tiene pruebas ocultas.
- `especificacion`: nula en las ejecuciones guardadas antes de que existiera la columna.

Un nulo significa "no se midió"; nunca se reemplaza por 0.

**Bases anteriores:** al abrir una base creada con una versión anterior, las columnas que falten se agregan vacías (`ALTER TABLE … ADD COLUMN`). No se borra ni se cambia ningún dato existente.

## Tabla `decisiones_humanas`

| Campo | Tipo | Nulo | Descripción |
|---|---|---|---|
| `id` | INTEGER | No | Clave primaria, autoincremental |
| `ejecucion_id` | INTEGER | No | Clave foránea a `ejecuciones.id`, única |
| `decision` | TEXT | No | `aprobado` o `rechazado` |
| `quien` | TEXT | No | Nombre de quien decide (texto libre; no hay usuarios ni inicio de sesión) |
| `fecha` | TEXT | No | ISO 8601 |
| `comentario` | TEXT | Sí | Motivo opcional |

Solo se permite para ejecuciones con `veredicto = revision_humana` (RN-07).

## Cálculos de la comparación (RN-08)

Se obtienen con consultas, no se guardan:

- **Defecto escapado:** ejecución con `veredicto = aceptado` y `ocultas_fallidas > 0`.
- **Rechazo de código correcto:** ejecución con `veredicto = rechazado` y `ocultas_fallidas = 0` (no nulo).
- **Revisión humana:** porcentaje de ejecuciones `con_controles` con `veredicto = revision_humana`.
- **Tiempo y llamadas:** promedio de `duracion_segundos` y `llamadas_modelo` por modo.
- **Ejecuciones fallidas:** las de `estado = error`, contadas aparte y excluidas de lo anterior (RN-10).

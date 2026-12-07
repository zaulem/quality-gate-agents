# 05 — Plan de trabajo

**Disponibles:** del domingo 6 al lunes 14 de diciembre de 2026 (presentación el 14 a las 6:30 PM; entrega en Teams ese mismo día a las 5:30 PM).

## Principio: construir por capas

Primero un núcleo que funcione de punta a punta; después las capas de valor. Si se acorta el tiempo, se recortan capas, no el núcleo.

## Fases

| # | Fase | Resultado | Días sugeridos |
|---|---|---|---|
| 0 | Verificación inicial | `docs/04-verificacion-inicial.md` completo | Dom 6 |
| 1 | Repositorio | Repo, ramas, plantillas de issue y PR, CI básico, `AI-LOG.md` | Dom 6 |
| 2 | Specs | `specs/` completo y aprobado | Lun 7 – Mar 8 |
| 3 | Catálogo | 2 o 3 especificaciones de ejemplo + sus pruebas ocultas | Mar 8 |
| 4 | Núcleo por consola | MCP → agentes → pruebas y cobertura → control de calidad → SQLite, con una especificación | Mié 9 – Jue 10 |
| 5 | Sitio web | Interfaz en Streamlit sobre el núcleo, con revisión humana | Vie 11 |
| 6 | Capas de valor | Pruebas de mutación y comparación con y sin controles | Sáb 12 |
| 7 | Cierre | README, diagrama final, presentación, resultados guardados para la demo, ensayo | Dom 13 |

## Mínimo viable (no se recorta)

- Una especificación servida por MCP.
- Los tres agentes con roles separados, coordinados por el orquestador.
- Ejecución de pruebas y medición de cobertura en el sandbox.
- Control de calidad determinista con veredicto: aceptar, rechazar o revisión humana.
- Registro en SQLite.
- Sitio web que ejecuta y muestra el resultado.

## Se recorta en este orden si falta tiempo

1. Diseño visual de la interfaz.
2. Tercera especificación del catálogo.
3. Pruebas de mutación (se mantiene la medición con pruebas ocultas).
4. Comparación automatizada con y sin controles (se puede presentar con una tabla de corridas guardadas).

## Demo

- Una corrida completa puede tardar varios minutos: no cabe en vivo en 4 minutos.
- Preparar con anticipación ejecuciones guardadas en la base de datos para mostrar resultados y la comparación.
- En vivo, mostrar como mucho una corrida corta o la pantalla de revisión humana.

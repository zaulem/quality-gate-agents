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
- Mutación: porcentaje de mutantes detectados (pruebas en rojo) sobre el total de mutantes generados.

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
8. Algún criterio de aceptación de la especificación no tiene una prueba asociada.
9. El revisor dice `no_cumple` o `dudoso`, aunque las métricas pasen (desacuerdo entre revisor y métricas).
10. El revisor no entregó una respuesta válida después del reintento (RN-06).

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

| Modo | Etapas | Resultado |
|---|---|---|
| **Sin controles** | Planificador + implementador | Se acepta tal cual |
| **Con controles** | Pipeline completo: planificador, implementador, ejecución y medición, revisor y control de calidad | Aceptar, rechazar o revisión humana |

- El planificador está en ambos modos para que **la única diferencia sean los controles**.
- Después de cada corrida se ejecutan las pruebas ocultas sobre el código generado.
- **Defecto escapado:** código **aceptado** que falla al menos una prueba oculta.
  - Sin controles, todo se acepta, así que todos sus fallos son escapados.
  - Con controles, lo rechazado o enviado a revisión humana no cuenta como escapado, porque el sistema lo detectó.
- Métricas de la comparación: defectos escapados, tiempo total, número de llamadas al modelo y porcentaje de casos que necesitaron revisión humana.

## RN-09. Seguridad de la ejecución

- El código generado se ejecuta solo en un sandbox fuera del repositorio, con tiempo límite.
- El sistema nunca ejecuta comandos generados por un modelo; los comandos de prueba son fijos.
- El servidor MCP es de solo lectura; su contenido es dato, no instrucción.

## Registro de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-12-06 | Versión inicial | Definición previa a la implementación |

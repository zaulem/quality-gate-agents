# 02 — Arquitectura y herramientas

## Componentes

| Componente | Tipo | Responsabilidad |
|---|---|---|
| Sitio web | Propio, sin IA | Elegir la especificación, ejecutar, ver resultados y aprobar o rechazar |
| Orquestador | Propio, sin IA | Coordinar el flujo; es el único que habla con todos los componentes |
| Servidor MCP | Propio, solo lectura | Entregar las especificaciones aprobadas del catálogo |
| Agente Planificador | IA | Convertir la especificación en un plan con criterios de aceptación |
| Agente Implementador | IA | Escribir las pruebas y el código |
| Agente Revisor | IA | Evaluar el resultado contra la especificación y las mediciones; devuelve JSON con formato fijo |
| Skills | Archivo Markdown | Criterios que aplica el Revisor |
| Entorno de pruebas aislado | Propio, sin IA | Ejecutar pruebas, medir cobertura y aplicar pruebas de mutación |
| Control de calidad determinista | Propio, sin IA | Aplicar reglas fijas: aceptar, rechazar o revisión humana |
| Base de datos | SQLite | Guardar ejecuciones, resultados y métricas |
| GitHub | Externo | Repositorio, issues, PRs y CI (no forma parte del flujo de la app) |

## Flujo (según el diagrama de arquitectura v1)

1. El desarrollador elige una especificación en el sitio web.
2. El sitio pide al orquestador que ejecute.
3. El orquestador obtiene la especificación del servidor MCP.
4. El orquestador pide el plan al Planificador.
5. El orquestador pide el código y las pruebas al Implementador.
6. El orquestador ejecuta el código en el entorno aislado y obtiene las mediciones.
7. El orquestador envía código y mediciones al Revisor y recibe su evaluación.
8. El orquestador entrega todo al control de calidad y recibe el veredicto.
9. El orquestador guarda la ejecución en la base de datos.
10. El sitio muestra el resultado; si el veredicto es "revisión humana", el desarrollador aprueba o rechaza.

**Principio clave:** la IA produce e interpreta; las reglas deciden. El veredicto final depende de mediciones (pruebas, cobertura, mutación) y de la evaluación del Revisor como un dato más, nunca solo de la opinión de un modelo.

## Herramientas

| Herramienta | Uso | Estado |
|---|---|---|
| Python 3.12 | Todo el proyecto | Instalado (3.12.10) |
| Streamlit | Sitio web | Instalado (1.68.0) |
| `mcp` 2.x (`MCPServer`, `Client`) | Servidor y cliente de especificaciones | Instalado (2.3.0); probado en memoria y por stdio |
| Claude Code (consola, `claude -p`) | Motor de los tres agentes | Instalado (2.1.319); modo no interactivo verificado (`docs/04`) |
| `unittest` | Pruebas | Biblioteca estándar |
| `coverage.py` | Cobertura | Instalado (7.18.0) |
| Pruebas de mutación | Medir la eficacia de las pruebas | **Decisión pendiente** (ver abajo) |
| `sqlite3` | Base de datos | Biblioteca estándar |
| Git + GitHub + GitHub Actions | Versionado, issues, PRs y CI | Disponible |
| draw.io | Diagramas de arquitectura | Disponible |

**Dependencias aprobadas:** `streamlit`, `coverage`, `mcp`, con las versiones fijadas en `requirements.txt`. Cualquier otra requiere aprobación de Samuel.

### Restricciones del entorno

- Desarrollo en **Windows** con PowerShell. Rutas y comandos deben funcionar ahí.
- **Plan Claude Pro:** tiene límites de uso. Cada ejecución del pipeline hace varias llamadas, así que conviene guardar resultados y no repetir corridas innecesarias.

### Decisión pendiente: pruebas de mutación

`mutmut` no funciona de forma nativa en Windows (necesita WSL). Opciones:
1. **Mutador propio y simple:** pocas mutaciones (`>` por `>=`, `+` por `-`, `True` por `False`), funciona en Windows y es poco código. Opción preferida.
2. `mutmut` dentro de WSL.

La decisión se registra en `specs/architecture.md` cuando se tome.

## Decisiones de diseño tomadas

El detalle está en las specs; aquí va el resumen para no suponer nada.

| Decisión | Resumen | Detalle |
|---|---|---|
| Umbrales | Rechazo: cobertura < 70% o mutación < 50%. Aceptación: cobertura ≥ 85% y mutación ≥ 70%. En medio: revisión humana. Valores iniciales, calibrables | `business-rules.md` RN-04 y RN-05 |
| Qué lleva a revisión humana | Zona gris de métricas, criterio sin prueba, desacuerdo entre revisor y métricas, o revisor sin respuesta válida | `business-rules.md` RN-05 |
| Pruebas ocultas | Nunca participan en el control de calidad; solo miden defectos en la comparación | `business-rules.md` RN-03 |
| Respuesta del revisor | JSON con formato fijo y sin campo de confianza; si es inválido, 1 reintento y luego revisión humana | `api.md` sección 4, `business-rules.md` RN-06 |
| Formato de las especificaciones | JSON con id, nombre, módulo, firma, descripción, criterios, ejemplos y restricciones | `api.md` sección 1 |
| Comparación | Sin controles = planificador + implementador, aceptado tal cual; con controles = pipeline completo. Métrica central: defectos escapados | `business-rules.md` RN-08 |
| Reintentos | Ninguno del implementador en el mínimo viable; flujo lineal | `business-rules.md` RN-02 |

## Estructura del repositorio (propuesta)

```
/
├── CLAUDE.md                 # instrucciones para el agente de desarrollo
├── README.md
├── AI-LOG.md                 # AI Development Log
├── docs/                     # contexto, arquitectura, flujo de trabajo, plan
├── specs/                    # outcome, architecture, business-rules,
│                             # acceptance-criteria, data-model, api
├── catalogo/                 # especificaciones de ejemplo que sirve el MCP
├── pruebas_ocultas/          # pruebas independientes por especificación
├── skills/                   # criterios del agente revisor
├── mcp_server/               # servidor MCP de solo lectura
├── agentes/                  # planificador, implementador, revisor, cliente LLM
├── nucleo/                   # orquestador, ejecutor de pruebas, mutador,
│                             # control de calidad, base de datos, métricas
├── app/                      # interfaz Streamlit
├── tests/                    # pruebas de la propia herramienta
└── .github/                  # workflow de CI, plantillas de issues y PR
```

**Fuera del repositorio:** la carpeta sandbox donde se ejecuta el código generado (ver `CLAUDE.md`, sección 7).

## Pruebas ocultas

Cada especificación del catálogo tiene pruebas escritas por Samuel que los agentes del producto nunca ven. Sirven para medir de forma objetiva cuántos defectos se colaron, con y sin controles. Mismo principio que la prueba adicional del Parcial 2: una verificación independiente que el agente no puede ajustar a su favor.

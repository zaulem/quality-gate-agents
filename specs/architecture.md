# Arquitectura

Qué piezas forman la herramienta, cómo se comunican, con qué herramientas se construye y qué decisiones se tomaron, con su motivo.

**Principio clave:** la IA produce e interpreta; las reglas deciden. El veredicto depende de mediciones (pruebas, cobertura, mutación). La evaluación del revisor es un dato más, nunca la única base de la decisión.

## 1. Diagrama

![Arquitectura v2](img/arquitectura-v2.jpg)

| Versión | Fecha | Cambio |
|---|---|---|
| [v1](img/arquitectura-v1.jpg) | 2026-11-30 | Diseño inicial, con el orquestador como centro |
| [v2](img/arquitectura-v2.jpg) | 2026-12-13 | Se agregan el asistente de especificaciones y las solicitudes libres (D7), con las especificaciones en JSON que lee el servidor MCP. También se agregan las pruebas ocultas (solo del catálogo), el skill del implementador, las decisiones humanas en la base de datos y los pasos que omite el modo sin controles |

Las decisiones D1 a D6 no agregan ni quitan componentes del diagrama; la D7 sí (asistente y solicitudes libres), y por eso se publicó la v2. La v1 se conserva como historial.

## 2. Componentes

| Componente | Tipo | Responsabilidad | Carpeta |
|---|---|---|---|
| Sitio web | Propio, sin IA | Pedir una función (formulario y aprobación de la especificación), correr el experimento de la comparación, ver resultados y aprobar o rechazar | `app/` |
| Orquestador | Propio, sin IA | Coordinar el flujo; es el único que habla con todos los componentes | `nucleo/` |
| Servidor MCP | Propio, solo lectura | Entregar las especificaciones aprobadas: las del catálogo y las peticiones libres aprobadas | `mcp_server/`, `catalogo/`, `solicitudes/` |
| Asistente de especificaciones | IA | Proponer una especificación a partir de una frase; no decide nada y no es uno de los tres agentes (D7) | `agentes/` |
| Solicitudes libres | Propio, sin IA | Validar y guardar las peticiones libres aprobadas | `nucleo/` |
| Agente Planificador | IA | Convertir la especificación en un plan con criterios de aceptación | `agentes/` |
| Agente Implementador | IA | Escribir las pruebas y el código | `agentes/` |
| Agente Revisor | IA | Evaluar el resultado contra la especificación y las mediciones; devuelve JSON con formato fijo | `agentes/` |
| Cliente de IA | Propio | Único punto que llama a Claude Code (decisión D4) | `agentes/` |
| Skills | Archivo Markdown | Criterios del implementador (cómo escribir el código y las pruebas) y del revisor (cómo evaluarlos) | `skills/` |
| Entorno de pruebas aislado | Propio, sin IA | Ejecutar pruebas, medir cobertura y aplicar pruebas de mutación | `nucleo/` + sandbox fuera del repo |
| Control de calidad determinista | Propio, sin IA | Aplicar reglas fijas: aceptar, rechazar o revisión humana | `nucleo/` |
| Base de datos | SQLite | Guardar ejecuciones, resultados y métricas | `nucleo/` |
| GitHub | Externo | Repositorio, issues, PRs y CI (no forma parte del flujo de la app) | `.github/` |

## 3. Flujo

1. El desarrollador elige una especificación en el sitio web, o describe una función nueva y aprueba la especificación que propone el asistente (D7).
2. El sitio pide al orquestador que ejecute.
3. El orquestador obtiene la especificación del servidor MCP.
4. El orquestador pide el plan al planificador.
5. El orquestador pide el código y las pruebas al implementador.
6. El orquestador ejecuta el código en el entorno aislado y obtiene las mediciones.
7. El orquestador envía código y mediciones al revisor y recibe su evaluación.
8. El orquestador entrega todo al control de calidad y recibe el veredicto.
9. El orquestador guarda la ejecución en la base de datos.
10. El sitio muestra el resultado; si el veredicto es "revisión humana", el desarrollador aprueba o rechaza.

En el modo "sin controles" de la comparación se omiten los pasos 6 a 8 (ver `business-rules.md` RN-08). Con controles, si ya hay un rechazo seguro se omiten la mutación o el revisor (RN-05). Antes del paso 9, en los dos modos, el orquestador ejecuta las pruebas ocultas en el entorno aislado (RN-08).

## 4. Herramientas

| Herramienta | Uso | Versión |
|---|---|---|
| Python | Todo el proyecto | 3.12.10 |
| Streamlit | Sitio web | 1.68.0 |
| `mcp` (`MCPServer`, `Client`) | Servidor y cliente de especificaciones | 2.3.0 |
| Claude Code (`claude -p`) | Motor de los tres agentes | 2.1.319 |
| `unittest` | Pruebas | Biblioteca estándar |
| `coverage.py` | Cobertura | 7.18.0 |
| Mutador propio (`ast`) | Pruebas de mutación (decisión D5) | Biblioteca estándar |
| `sqlite3` | Base de datos | Biblioteca estándar |
| Git, GitHub y GitHub Actions | Versionado, issues, PRs y CI | — |
| draw.io | Diagramas | — |

**Dependencias aprobadas:** `streamlit`, `coverage` y `mcp`, con las versiones fijadas en `requirements.txt`. Cualquier otra requiere aprobación de Samuel.

**Restricciones del entorno:**
- Desarrollo en Windows con PowerShell; rutas y comandos deben funcionar ahí.
- Plan Claude Pro, con límites de uso. Cada ejecución hace varias llamadas, así que se guardan los resultados y se evitan corridas innecesarias.

## 5. Decisiones

Cada decisión se registra con fecha, motivo y efecto. La evidencia de las pruebas está en `docs/04-verificacion-inicial.md`.

### D1. Motor de los agentes: Claude Code en modo no interactivo
- **Fecha:** 2026-12-06
- **Decisión:** los tres agentes se ejecutan con `claude -p`, usando la suscripción (no una clave de API).
- **Motivo:** la verificación inicial confirmó que funciona desde Python, con salida JSON y respuestas de 2 a 9 segundos. `--bare` no sirve porque exige una clave de API.
- **Efecto:** no se necesitan claves ni dependencias nuevas. Si dejara de funcionar, las alternativas son la API de un proveedor u Ollama local, y el cambio se registraría aquí.

### D2. Aislamiento de los agentes del producto
- **Fecha:** 2026-12-06
- **Decisión:** dos capas de protección.
  1. Toda llamada usa `claude -p --output-format json --no-session-persistence --safe-mode --tools ""`. `--safe-mode` ignora `CLAUDE.md`, skills, plugins y hooks; `--tools ""` quita todas las herramientas, así que el agente solo recibe texto y devuelve texto.
  2. El código generado se ejecuta en una carpeta sandbox **fuera del repositorio**, con tiempo límite y comandos fijos.
- **Motivo:** la prueba de aislamiento mostró que sin `--safe-mode` el agente hereda el `CLAUDE.md` de su carpeta.
- **Efecto:** el prompt va por stdin, la carpeta de trabajo es el sandbox y el orquestador, no el agente, escribe los archivos generados.

### D3. Modelo: Sonnet para los tres agentes
- **Fecha:** 2026-12-07
- **Decisión:** los tres agentes usan Sonnet (`--model sonnet`). El nombre del modelo es una constante en el cliente de IA.
- **Motivo:** sin `--model`, Claude Code usa Opus, que consume más del plan. Las tareas son funciones pequeñas, y en la prueba Sonnet generó un módulo con 14 pruebas que pasaron con 100% de cobertura, en 8.9 s.
- **Efecto:** cambiar de modelo de Claude (por ejemplo, a Haiku u Opus) es editar una sola línea.

### D4. Cliente único de IA
- **Fecha:** 2026-12-07
- **Decisión:** solo `agentes/cliente_llm.py` llama a Claude Code. Los tres agentes usan su función `consultar(...)`, cuyo contrato exacto se define en `api.md`.
- **Motivo:**
  - Las opciones de seguridad de D2 se escriben en un solo lugar y no se repiten en cada agente.
  - El CI de GitHub no tiene Claude; con un solo punto de llamada, las pruebas pueden simular la respuesta.
- **Efecto:** fuera de alcance: otros proveedores de IA, elegir la IA desde la web y claves de API.

### D5. Pruebas de mutación con un mutador propio
- **Fecha:** 2026-12-07
- **Decisión:** se escribe un mutador simple, `nucleo/mutador.py`, con el módulo `ast` de la biblioteca estándar, en lugar de usar `mutmut`.
- **Motivo:** `mutmut` no funciona de forma nativa en Windows (necesita WSL). Un mutador propio no agrega dependencias y se estima en unas 100 líneas.
- **Funcionamiento:**
  1. Recorre el código generado y crea un mutante por cada operador que encuentra, cambiando uno a la vez:

     | Original | Mutación |
     |---|---|
     | `<` / `<=` | `<=` / `<` |
     | `>` / `>=` | `>=` / `>` |
     | `==` / `!=` | `!=` / `==` |
     | `+` / `-` | `-` / `+` |
     | `True` / `False` | `False` / `True` |
     | `and` / `or` | `or` / `and` |

  2. Ejecuta las pruebas del implementador contra cada mutante, en el sandbox y con tiempo límite.
  3. Un mutante es **detectado** si alguna prueba falla o si se agota el tiempo.
  4. Puntaje de mutación = mutantes detectados / mutantes generados × 100.
- **Carpeta nueva por ejecución:** cada mutante se ejecuta en una subcarpeta nueva del sandbox, que se borra al terminar. Así Python nunca reutiliza un `.pyc` de un mutante anterior (dos mutantes pueden tener el mismo tamaño y la misma fecha de modificación) y dos ejecuciones simultáneas no se pisan.
- **Limitación conocida:** algunos mutantes son equivalentes (cambian el código pero no el resultado) y ninguna prueba puede detectarlos, lo que baja un poco el puntaje. Por eso los umbrales de `business-rules.md` RN-04 son calibrables.
- **Efecto:** las pruebas de mutación funcionan en Windows y en el CI sin instalar nada más.

### D6. Interfaz con componentes nativos de Streamlit y tema propio
- **Fecha:** 2026-12-09
- **Decisión:** la interfaz usa los componentes nativos de Streamlit y un tema propio en `.streamlit/config.toml`, con paletas `[theme.light]` y `[theme.dark]` inspiradas en tonos verde esmeralda, menta, amarillo y lavanda. Solo se agrega CSS para la banda del encabezado, el switch, el submenú y las insignias del veredicto, y para ocultar la barra superior de Streamlit, así la banda queda arriba del todo.
- **Motivo:** el tema lo aplica Streamlit a todos sus componentes, incluidas las tablas, que no obedecen al CSS. Repintar la página con CSS propio sería frágil: depende de clases internas que cambian entre versiones.
- **Estructura:** arriba del todo va una banda con el título, una descripción para el usuario y el switch de tema; debajo, un submenú propio con las páginas (`st.page_link`). Las dos se repiten en todas las páginas. La navegación de Streamlit queda oculta (`st.navigation(position="hidden")`).
- **Contraste:** el texto principal y los botones cumplen al menos 4.5:1 en los dos modos. El esmeralda de los botones del modo claro es `#15805A` (4.9:1 con texto blanco); el de la referencia, `#1FA971`, da 3.0:1 y queda solo como acento.
- **Cambio de tema:** un switch con sol y luna alterna entre claro y oscuro. Antes de tocarlo, la página sigue al sistema. Python no puede cambiar el tema (`st.context.theme` es de solo lectura), así que el switch usa JavaScript (`st.html` con `unsafe_allow_javascript`) y llama a la función con que Streamlit cambia su tema, sin recargar la página. Esa función es interna de Streamlit 1.68; si una versión futura la cambia, el switch guarda la preferencia en el navegador (`stActiveTheme-<ruta>-v2`) y recarga la página. Si ambas fallan, la página sigue al sistema. Con `toolbarMode="minimal"`, Streamlit no muestra su propio menú de tema.
- **Privacidad y alcance de red:** la interfaz solo escucha en `localhost` y no envía estadísticas de uso a Streamlit (`config.toml`).
- **Ejecución:** corre en la misma sesión; mientras corre, los controles de la página se desactivan y se avisa que no se cambie de página, porque Streamlit interrumpe el script ante una nueva interacción. El avance se muestra con una barra de progreso y la lista de etapas (hechas, en curso y pendientes), sin elementos desplegables.
- **Pruebas ocultas en pantalla:** no se muestran al terminar una ejecución, porque no influyen en el veredicto. Se ven en el Historial, con una explicación, y en la Comparación, que es donde se usan.
- **Comparación legible:** la página explica qué se compara, abre con una conclusión en una frase calculada con los datos, muestra una tabla por especificación, lista las corridas problemáticas (defectos escapados y rechazos de código correcto) con acceso a su detalle, y avisa si hay pocas corridas o si están desbalanceadas entre modos.

### D7. Modo libre: petición escrita por la persona, con un asistente que propone la especificación
- **Fecha:** 2026-12-13
- **Decisión:** la página principal, "Generar", permite pedir una función nueva. La persona escribe una frase, el asistente propone nombre, firma, descripción y reglas, la persona corrige y aprueba cada regla, y se guarda como especificación libre en `solicitudes/`. El servidor MCP la sirve junto al catálogo y el orquestador la ejecuta como cualquier otra, siempre con controles. El formulario también se puede llenar a mano, sin asistente. La página "Experimento" conserva el catálogo y los dos modos para la comparación; Historial y Comparación siguen igual, y la Comparación solo cuenta el catálogo.
- **Motivo:** la herramienta solo aceptaba las 3 especificaciones del catálogo, y la persona usuaria espera pedir una función propia. El catálogo se queda como banco de pruebas, porque medir defectos escapados exige pruebas ocultas escritas de antemano.
- **Por qué el asistente no rompe el diseño:** antes se descartó que una IA convirtiera la idea en especificación porque se calificaría su propia tarea. Aquí solo redacta una propuesta: la persona aprueba las reglas (que definen qué es correcto) y el veredicto lo sigue dando el control determinista. Es un componente aparte de los tres agentes del tema.
- **Efecto:** el servidor MCP sigue siendo de solo lectura (la aplicación escribe en `solicitudes/`, no el servidor). Las ejecuciones libres no tienen pruebas ocultas y quedan fuera de la comparación (RN-08, RN-11). Si se usa el asistente, hay una consulta más a la IA antes de empezar la ejecución; no cuenta en `llamadas_modelo`. Reglas en RN-11 y formatos en `api.md` §9 y §10.

### Decisiones registradas en otras specs

| Decisión | Dónde |
|---|---|
| Umbrales de cobertura y mutación | `business-rules.md` RN-04 |
| Orden del veredicto y casos de revisión humana | `business-rules.md` RN-05 |
| Pruebas ocultas fuera del control de calidad | `business-rules.md` RN-03 |
| Reintentos (revisor y flujo lineal) | `business-rules.md` RN-02 y RN-06 |
| Comparación con y sin controles | `business-rules.md` RN-08 |
| Formatos de especificación y respuesta del revisor | `api.md` |

## 6. Estructura del repositorio

```
/
├── CLAUDE.md                 # instrucciones para el agente de desarrollo
├── README.md
├── CHANGELOG.md              # historial de cambios por etapa
├── AI-LOG.md                 # AI Development Log
├── docs/                     # contexto, flujo de trabajo, verificación y plan
├── specs/                    # outcome, architecture, business-rules,
│                             # acceptance-criteria, data-model, api
├── catalogo/                 # especificaciones de ejemplo que sirve el MCP
├── solicitudes/              # peticiones libres aprobadas (se crea al usar el modo libre, fuera de git)
├── pruebas_ocultas/          # pruebas independientes por especificación
├── skills/                   # criterios del implementador y del revisor
├── mcp_server/               # servidor MCP de solo lectura
├── agentes/                  # planificador, implementador, revisor, cliente de IA
├── nucleo/                   # orquestador, ejecutor de pruebas, mutador,
│                             # control de calidad, base de datos, métricas
├── app/                      # interfaz Streamlit: principal.py (entrada),
│                             # paginas/, detalle de ejecución, estilos
├── .streamlit/config.toml    # tema claro y oscuro (D6)
├── tests/                    # pruebas de la propia herramienta
└── .github/                  # CI y plantillas de issues y PR
```

**Fuera del repositorio:** la carpeta `sandbox/`, donde se ejecuta el código generado (decisión D2).

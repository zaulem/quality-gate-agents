# quality-gate-agents

Herramienta web en Python donde tres agentes de IA (planificador, implementador y revisor), coordinados por un orquestador, generan funciones pequeñas a partir de especificaciones servidas por MCP. Un **control de calidad determinista, sin IA**, decide si el código se acepta, se rechaza o pasa a revisión humana. Una comparación mide, con pruebas independientes, cuánto cuestan los controles y cuántos defectos evitan.

Proyecto final de Tópicos Especiales II, Universidad Tecnológica de Panamá.

---

## Contenido

1. [Qué es y qué problema resuelve](#1-qué-es-y-qué-problema-resuelve)
2. [Cómo funciona](#2-cómo-funciona)
3. [Requisitos](#3-requisitos)
4. [Instalación](#4-instalación)
5. [Ejecución](#5-ejecución)
6. [Cambiar el modelo de IA](#6-cambiar-el-modelo-de-ia)
7. [Pruebas](#7-pruebas)
8. [Resultados del experimento](#8-resultados-del-experimento)
9. [Seguridad y límites conocidos](#9-seguridad-y-límites-conocidos)
10. [Estructura del repositorio](#10-estructura-del-repositorio)
11. [Uso de IA en el desarrollo](#11-uso-de-ia-en-el-desarrollo)
12. [Créditos](#12-créditos)

---

## 1. Qué es y qué problema resuelve

Los asistentes de IA escriben código rápido, pero no garantizan que sea correcto ni que cumpla lo pedido. Quien los usa queda entre dos malas opciones: aceptar el código confiando en la IA, o revisarlo todo a mano y perder el tiempo ahorrado. Además, las pruebas que escribe la propia IA pueden pasar sin verificar lo importante.

Esta herramienta funciona como una línea de producción con control de calidad:

- **La IA fabrica:** tres agentes con roles separados convierten una especificación en código con sus pruebas.
- **Los controles inspeccionan:** pruebas, cobertura, pruebas de mutación, criterios de aceptación cubiertos y la opinión de un revisor, evaluados con reglas fijas.
- **La persona interviene solo en los casos dudosos:** el resto se acepta o se rechaza con evidencia.
- **Se mide el resultado:** la misma especificación se ejecuta con y sin controles, y unas pruebas ocultas, escritas de antemano y que ningún agente ve, dicen si el código aceptado era de verdad correcto.

El problema, el usuario y el resultado esperado están en [specs/outcome.md](specs/outcome.md).

## 2. Cómo funciona

### Flujo de una ejecución

```
Especificación (servidor MCP)
        │
        ▼
Planificador ──► Implementador ──► Ejecución aislada ──► Revisor ──► Control de calidad
 (plan)           (código y         (pruebas, cobertura,  (opinión)    (reglas fijas, sin IA)
                   pruebas)          mutación)                               │
                                                        ┌────────────────────┼────────────────────┐
                                                        ▼                    ▼                    ▼
                                                    Aceptado            Rechazado         Revisión humana
```

1. El orquestador pide la especificación al **servidor MCP**, que es de solo lectura.
2. El **planificador** escribe un plan.
3. El **implementador** escribe el código y sus pruebas. Cada prueba lleva en el nombre el criterio que verifica (`test_ac01_...`).
4. El código se ejecuta en una **carpeta aislada fuera del repositorio**, con tiempo límite. Allí se miden las pruebas y la cobertura (`coverage.py`) y se hacen las **pruebas de mutación**: el código se altera a propósito (un `<` por `<=`, un `+` por `-`) para comprobar que las pruebas detectan el error.
5. El **revisor** compara el código con la especificación y da su opinión.
6. El **control de calidad** aplica las reglas en orden y da el veredicto. Una IA nunca decide sola.
7. La ejecución se guarda en **SQLite** con todas sus mediciones y una copia de la especificación.

### Reglas del veredicto

| Métrica | Rechazo | Revisión humana | Aceptación |
|---|---|---|---|
| Cobertura | < 70 % | 70 % – 84 % | ≥ 85 % |
| Mutación | < 50 % | 50 % – 69 % | ≥ 70 % |

- **Rechazo:** el código no carga, excede el tiempo, alguna prueba falla o una métrica está bajo el mínimo.
- **Revisión humana:** una métrica está en la zona gris, algún criterio no tiene prueba, el revisor duda o no responde, o la mutación no se pudo medir porque el código no tiene operadores que alterar.
- **Aceptación:** en cualquier otro caso.

El detalle completo está en [specs/business-rules.md](specs/business-rules.md) (RN-04 y RN-05).

### Dos formas de pedir una función

- **Catálogo** (página Experimento): 3 especificaciones con pruebas ocultas escritas de antemano. Son la base de la comparación.

  | Id | Función |
  |---|---|
  | `tarifa-envio` | Tarifa de envío por tramos de peso |
  | `validar-fecha` | Lector estricto de fechas AAAA-MM-DD |
  | `comparar-versiones` | Comparador de versiones semánticas |

- **Petición libre** (página Generar): se describe la función con una frase, un asistente propone la especificación (nombre, firma, descripción y reglas) y la persona revisa y aprueba cada regla antes de generar. Siempre se ejecuta con controles. Se guarda con un identificador que termina en `-libre` (por ejemplo `contar-letra-006-libre`). Como no tiene pruebas ocultas, queda **fuera de la comparación**.

### Más detalle

| Tema | Documento |
|---|---|
| Componentes, decisiones y diagrama | [specs/architecture.md](specs/architecture.md) |
| Reglas de negocio | [specs/business-rules.md](specs/business-rules.md) |
| Formatos de datos entre componentes | [specs/api.md](specs/api.md) |
| Modelo de datos | [specs/data-model.md](specs/data-model.md) |
| Criterios de aceptación y sus pruebas | [specs/acceptance-criteria.md](specs/acceptance-criteria.md) |

## 3. Requisitos

- **Python 3.12.**
- **Claude Code** instalado, con la sesión iniciada y el comando `claude` disponible en la terminal. Los agentes se ejecutan a través de él, así que consumen el plan de la cuenta con la que se inició sesión. Instalación: [documentación oficial de Claude Code](https://docs.anthropic.com/en/docs/claude-code).
- **Git**, para clonar el repositorio.
- Se desarrolló y probó en **Windows 11**. Las pruebas automáticas también corren en Linux en la CI.

Dependencias de Python ([requirements.txt](requirements.txt)): `streamlit`, `coverage` y `mcp`.

## 4. Instalación

```bash
git clone https://github.com/zaulem/quality-gate-agents.git
cd quality-gate-agents
python -m pip install -r requirements.txt
```

Para comprobar que Claude Code responde:

```bash
claude --version
```

No hace falta ninguna clave ni archivo de configuración: la herramienta usa la sesión de Claude Code.

## 5. Ejecución

```bash
streamlit run app/principal.py
```

Se abre en http://localhost:8501. El servidor MCP no se inicia aparte: el orquestador lo arranca en cada ejecución. Para detener la aplicación, Ctrl+C en la terminal.

> Después de cambiar código en `nucleo/`, `agentes/` o `mcp_server/` hay que reiniciar la aplicación. Streamlit solo recarga por su cuenta los cambios en `app/`.

La base de datos (`quality_gate.db`) y la carpeta `solicitudes/` se crean solas con el primer uso y no se suben al repositorio. Un clon nuevo empieza sin ejecuciones.

### Páginas

| Página | Para qué sirve |
|---|---|
| **Generar** | Pedir una función propia. El asistente propone la especificación, se revisan y aprueban sus reglas, y los tres agentes la generan con controles. |
| **Experimento** | Ejecutar una especificación del catálogo con o sin controles, para la comparación. |
| **Historial** | Ver todas las ejecuciones: especificación usada, código, pruebas, salida, plan, opinión del revisor y reglas evaluadas. Las que esperan revisión humana tienen ahí el formulario para aprobarlas o rechazarlas. |
| **Comparación** | Comparar los dos modos: defectos escapados, rechazos de código correcto, revisión humana, duración y consultas a la IA. |

Una ejecución tarda entre 30 segundos y 2 minutos. Mientras corre, no hay que cambiar de página: la ejecución se interrumpiría.

### Desde la consola

El orquestador también se puede usar sin la interfaz:

```bash
python -m nucleo.orquestador tarifa-envio
python -m nucleo.orquestador tarifa-envio --sin-controles
```

## 6. Cambiar el modelo de IA

Los tres agentes y el asistente de Generar usan **Claude a través de Claude Code**. El modelo es una sola constante en [agentes/cliente_llm.py](agentes/cliente_llm.py):

```python
MODELO = "sonnet"   # también "opus" o "haiku"
```

El valor se pasa a Claude Code como `--model`. Después de cambiarlo hay que reiniciar la aplicación.

- **Por qué Sonnet:** sin `--model`, Claude Code usa Opus, que consume más del plan. Para funciones pequeñas, Sonnet fue suficiente (decisión D3 en [specs/architecture.md](specs/architecture.md)).
- **Efecto en la comparación:** cada ejecución guarda el modelo con que se hizo, y la Comparación usa solo las del modelo configurado. Las de otros modelos siguen en el Historial y la página indica cuántas quedan fuera. Así, cambiar de modelo no mezcla los promedios.
- **Otros proveedores de IA** (fuera de Claude) no están contemplados. Se decidió no prepararlo porque agregaba alcance sin aportar al objetivo del proyecto.

## 7. Pruebas

```bash
python -m unittest discover -s tests
```

Son **172 pruebas** de la propia herramienta, con `unittest`. No llaman a la IA: los agentes se simulan. Cada criterio de aceptación de [specs/acceptance-criteria.md](specs/acceptance-criteria.md) tiene al menos una prueba asociada.

La CI de GitHub Actions ([.github/workflows](.github/workflows)) las ejecuta en cada pull request y en cada cambio a `main`.

No hay que confundirlas con las **pruebas ocultas** de [pruebas_ocultas/](pruebas_ocultas/). Esas evalúan el código que generan los agentes, solo para la comparación. Nunca se envían a los agentes ni participan en el control de calidad.

## 8. Resultados del experimento

Se hicieron **18 ejecuciones**: las 3 especificaciones del catálogo, en los dos modos, 3 veces cada una, intercaladas y con Sonnet.

| | Con controles | Sin controles |
|---|---|---|
| Aceptadas | 9 de 9 | 9 de 9 |
| Defectos escapados | 0 | 0 |
| Rechazos de código correcto | 0 | — |
| Duración promedio | 54.3 s | 42.1 s |
| Consultas a la IA | 3 | 2 |

**Cómo leerlo:**
- Con especificaciones precisas, el modelo no dejó escapar defectos en ninguno de los dos modos, así que en esta muestra los controles **no evitaron defectos**.
- Su costo sí quedó medido: **+29 % de tiempo y +50 % de consultas** a la IA.
- Lo que aportan los controles es **evidencia**: cobertura, mutación y criterios cubiertos para cada resultado aceptado, en lugar de confiar en la IA.
- Con 3 corridas por caso, la muestra es pequeña: los números describen estas ejecuciones, no una tendencia general.

En la página Generar se probaron además peticiones libres reales. Una función que cuenta letras fue rechazada con el código correcto: la regla que propuso el asistente tenía un ejemplo equivocado, que se aprobó sin corregir, y la prueba lo siguió al pie de la letra. El caso muestra por qué cada regla se revisa antes de aprobarla.

La base de datos no se sube al repositorio. Estos resultados y su contexto están registrados en [AI-LOG.md](AI-LOG.md).

## 9. Seguridad y límites conocidos

### Cómo se protege la ejecución

- **Los agentes no tienen herramientas.** Claude Code se llama siempre con `claude -p --output-format json --no-session-persistence --safe-mode --tools ""`: el agente solo recibe texto y devuelve texto, sin acceso a archivos ni a comandos, e ignora `CLAUDE.md`, skills, plugins y hooks.
- **El orquestador escribe los archivos**, no el agente, y nunca ejecuta comandos de shell generados por un modelo.
- **El código generado corre en un sandbox fuera del repositorio**: una carpeta nueva en `../sandbox/` por ejecución, con tiempo límite, que se borra al terminar.
- **El servidor MCP es de solo lectura.** Lo que devuelve es un dato, no una instrucción.
- **El texto de una petición libre nunca arma rutas de archivo.** El nombre del módulo sale de la firma validada con `ast`, reducido a letras, números y guion bajo, y siempre lleva un número.

### Límites

- **El sandbox es una carpeta, no un contenedor.** El código generado corre con los permisos del usuario del sistema. En el flujo normal trabaja solo dentro de su carpeta, pero si el código o sus pruebas usaran una ruta absoluta, nada lo impediría. El aislamiento completo (por ejemplo, Docker) queda como trabajo futuro.
- **Las peticiones libres no tienen pruebas ocultas**, así que no se puede medir si tienen defectos escapados; por eso no entran en la comparación. Su calidad depende de las reglas aprobadas por la persona.
- **La trazabilidad de criterios es por nombre:** una prueba llamada `test_ac03_...` cuenta como prueba del AC03. El contenido lo vigilan el revisor, la mutación y, en el catálogo, las pruebas ocultas.
- **La mutación usa un conjunto pequeño de operadores** (comparaciones, `+`/`-`, `and`/`or` y `True`/`False`). Un código sin ellos da mutación no medible y pasa a revisión humana.
- **Pensada para un solo usuario en su equipo:** no tiene inicio de sesión. Si dos personas aprobaran a la vez peticiones de funciones distintas, podrían recibir el mismo número.
- **Muestra pequeña:** 3 especificaciones y 3 corridas por modo.

## 10. Estructura del repositorio

```
quality-gate-agents/
├── app/               # interfaz Streamlit: principal.py (entrada), paginas/, progreso, detalle, estilos
├── agentes/           # planificador, implementador, revisor, asistente y el cliente único de IA
├── nucleo/            # orquestador, ejecutor, mutador, control de calidad, base de datos, métricas, solicitudes
├── mcp_server/        # servidor MCP de solo lectura y su cliente
├── catalogo/          # especificaciones del catálogo (JSON)
├── pruebas_ocultas/   # pruebas independientes por especificación, solo para la comparación
├── skills/            # criterios del implementador y del revisor
├── specs/             # fuente de verdad: outcome, arquitectura, reglas, API, modelo de datos, criterios
├── docs/              # contexto, flujo de trabajo, verificación inicial y plan
├── tests/             # pruebas de la herramienta
├── .github/           # CI y plantillas de issues y pull requests
├── .streamlit/        # tema claro y oscuro
├── AI-LOG.md          # registro del desarrollo con IA
├── CHANGELOG.md       # historial de cambios por etapa
└── CLAUDE.md          # instrucciones para el agente de desarrollo
```

Se crean con el uso y no se suben a git: `quality_gate.db` (ejecuciones), `solicitudes/` (peticiones libres aprobadas) y `../sandbox/` (ejecución aislada, fuera del repositorio).

## 11. Uso de IA en el desarrollo

El proyecto se construyó con Claude Code como agente de desarrollo, bajo las reglas de [CLAUDE.md](CLAUDE.md):

- la especificación va antes que el código;
- cada cambio va en su issue, su rama y su pull request;
- la aprobación final siempre es humana.

Lo que cambió en cada etapa está en [CHANGELOG.md](CHANGELOG.md). Cada tarea quedó registrada en [AI-LOG.md](AI-LOG.md) con lo que se pidió, lo que hizo el agente, los errores encontrados y lo que se corrigió en la revisión. La política del registro está en [specs/ai-log.md](specs/ai-log.md).

## 12. Créditos

**Samuel Sáenz.** Proyecto final individual de Tópicos Especiales II, Licenciatura en Desarrollo y Gestión de Software, Universidad Tecnológica de Panamá, 2026.

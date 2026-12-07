# 04 — Verificación inicial (antes de escribir código)

Objetivo: confirmar que todo lo que el proyecto necesita funciona en la laptop de Samuel **antes** de construir. Si algo falla aquí, se cambia la herramienta ahora y se documenta, no a mitad de semana.

Cada punto se marca solo con evidencia real (salida del comando).

## 1. Herramientas base

- [ ] `python --version` → 3.12.x
- [ ] `git --version`
- [ ] `git config user.name` y `git config user.email` configurados
- [ ] Acceso a GitHub con la cuenta **zaulem** (push a un repo de prueba o al del proyecto)

## 2. Dependencias de Python

- [ ] `python -m pip install streamlit coverage`
- [ ] `python -c "import streamlit, coverage, mcp; print('ok')"`
- [ ] `python -c "from mcp.server import MCPServer; from mcp import Client; print('ok')"`

## 3. Claude Code en modo no interactivo (riesgo principal)

Todo el proyecto depende de que el orquestador pueda llamar a Claude Code desde Python.

- [ ] `claude --version`
- [ ] `claude --help`: revisar y anotar las opciones disponibles para modo no interactivo, formato de salida y restricción de herramientas/permisos.
- [ ] Llamada mínima desde la terminal: `claude -p "Responde solo: hola"`
- [ ] Llamada con salida estructurada: `claude -p "Responde solo: hola" --output-format json`
- [ ] Llamada desde un script de Python con `subprocess`, leyendo la respuesta.
- [ ] Llamada ejecutada desde una carpeta **fuera** del repositorio, para confirmar que no carga el `CLAUDE.md` del proyecto.
- [ ] Anotar el tiempo de respuesta de cada llamada.
- [ ] Anotar el consumo aproximado del plan Pro después de varias llamadas.

**Si falla:** alternativas, en orden: API de un proveedor (con costo o capa gratuita) u Ollama local (más lento y de menor calidad en esta laptop). La decisión se documenta en `specs/architecture.md`.

## 4. Codificación en Windows

- [ ] Leer y escribir un archivo con tildes (`"Título"`) usando `encoding="utf-8"` sin errores.
- [ ] La salida de `subprocess` con texto en español se lee correctamente.

## 5. Ejecución aislada

- [ ] Crear una carpeta sandbox **fuera del repositorio** y ejecutar ahí un `unittest` de prueba con tiempo límite (`timeout`) desde Python.
- [ ] Ejecutar `coverage run -m unittest` en esa carpeta y leer el porcentaje.

## 6. Resultado

Al terminar, registrar en `AI-LOG.md` (o en `specs/architecture.md`, si hubo cambios de herramienta):
- Qué se verificó y qué salió.
- Tiempo promedio por llamada a Claude Code.
- Cualquier decisión tomada (por ejemplo, cambio de motor).

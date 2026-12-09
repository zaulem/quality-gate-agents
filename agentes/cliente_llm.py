"""Cliente de IA: el único módulo que llama a Claude Code (architecture.md D2–D4, api.md §8).

Siempre usa las opciones de aislamiento: sin CLAUDE.md, skills, plugins ni
herramientas. El mensaje va por stdin y la carpeta de trabajo es el sandbox.
"""
import json
import shutil
import subprocess

from nucleo.ejecutor import CARPETA_SANDBOX

MODELO = "sonnet"
TIEMPO_LIMITE = 120  # segundos
OPCIONES_AISLAMIENTO = (
    "--output-format", "json",
    "--no-session-persistence",
    "--safe-mode",
    "--tools", "",
)


class ErrorClienteIA(Exception):
    """Claude Code falló, se excedió el tiempo o la respuesta no tiene el formato pedido."""


def construir_comando(instrucciones, esquema=None):
    """Comando fijo de Claude Code; solo cambian las instrucciones del rol y el esquema."""
    ejecutable = shutil.which("claude") or "claude"
    comando = [ejecutable, "-p", *OPCIONES_AISLAMIENTO, "--model", MODELO, "--system-prompt", instrucciones]
    if esquema is not None:
        comando += ["--json-schema", json.dumps(esquema, ensure_ascii=False)]
    return comando


def consultar(instrucciones, mensaje, esquema=None):
    """Envía el mensaje a Claude con el rol indicado.

    Devuelve el objeto validado (structured_output) si se pasó esquema, o el
    texto de la respuesta si no. Lanza ErrorClienteIA ante cualquier fallo.
    """
    CARPETA_SANDBOX.mkdir(parents=True, exist_ok=True)
    try:
        proceso = subprocess.run(
            construir_comando(instrucciones, esquema),
            input=mensaje,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIEMPO_LIMITE,
            cwd=CARPETA_SANDBOX,
        )
    except subprocess.TimeoutExpired as error:
        raise ErrorClienteIA(f"Claude no respondió en {TIEMPO_LIMITE} s") from error
    except OSError as error:
        raise ErrorClienteIA(f"No se pudo ejecutar Claude Code: {error}") from error

    if proceso.returncode != 0:
        detalle = (proceso.stderr or proceso.stdout).strip()[:500]
        raise ErrorClienteIA(f"Claude Code terminó con código {proceso.returncode}: {detalle}")
    try:
        respuesta = json.loads(proceso.stdout)
    except json.JSONDecodeError as error:
        raise ErrorClienteIA("La salida de Claude Code no es JSON") from error
    if respuesta.get("is_error"):
        raise ErrorClienteIA(f"Claude devolvió un error: {respuesta.get('result')}")

    if esquema is None:
        return respuesta.get("result", "")
    if respuesta.get("structured_output") is None:
        raise ErrorClienteIA("Claude no entregó la respuesta estructurada pedida")
    return respuesta["structured_output"]

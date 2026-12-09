"""Cliente MCP que usa el orquestador para pedir especificaciones.

Lanza el servidor como proceso aparte y habla con él por stdio. Las funciones
son normales (no asíncronas), para que el orquestador no dependa de asyncio.
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

RUTA_SERVIDOR = Path(__file__).resolve().with_name("servidor.py")


class ErrorMCP(Exception):
    """El servidor MCP devolvió un error (por ejemplo, un id inexistente)."""


def _destino(servidor):
    """El servidor en memoria (pruebas) o el proceso aparte por stdio (uso normal)."""
    if servidor is not None:
        return servidor
    return StdioServerParameters(command=sys.executable, args=[str(RUTA_SERVIDOR)])


async def _llamar(herramienta, argumentos, servidor):
    async with Client(_destino(servidor)) as cliente:
        resultado = await cliente.call_tool(herramienta, argumentos)
    if resultado.is_error:
        raise ErrorMCP(resultado.content[0].text)
    return resultado


def listar_especificaciones(servidor=None):
    """Lista de {id, nombre}."""
    resultado = asyncio.run(_llamar("listar_especificaciones", {}, servidor))
    return resultado.structured_content["result"]


def obtener_especificacion(id_especificacion, servidor=None):
    """La especificación completa. Lanza ErrorMCP si no existe."""
    resultado = asyncio.run(_llamar("obtener_especificacion", {"id": id_especificacion}, servidor))
    return json.loads(resultado.content[0].text)

"""Servidor MCP de solo lectura del catálogo (api.md §1 y §2).

Valida el catálogo al iniciar y busca cada especificación por el id que
contiene su JSON, nunca usando el id para armar una ruta de archivo.

Se ejecuta como proceso aparte: python mcp_server/servidor.py
"""
import json
import logging
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

CARPETA_CATALOGO = Path(__file__).resolve().parents[1] / "catalogo"
# Peticiones libres aprobadas (RN-11): las escribe la aplicación, el servidor solo las lee.
CARPETA_SOLICITUDES = Path(__file__).resolve().parents[1] / "solicitudes"
# La librería registra como INFO cada id rechazado; solo interesan los avisos.
logging.getLogger("mcp").setLevel(logging.WARNING)

CAMPOS_OBLIGATORIOS = ("id", "nombre", "modulo", "firma", "descripcion", "criterios", "ejemplos")
CAMPOS_OBLIGATORIOS_LIBRE = ("id", "nombre", "modulo", "firma", "descripcion", "criterios")  # ejemplos puede ir vacío


def es_id_libre(identificador):
    """Misma regla que nucleo.solicitudes.es_libre (el servidor corre aparte y no importa nucleo)."""
    texto = str(identificador)
    return texto.startswith("libre-") or texto.endswith("-libre")


class CatalogoInvalido(Exception):
    """El catálogo tiene un JSON roto, un campo obligatorio faltante o un id repetido."""


def cargar_catalogo(carpeta=CARPETA_CATALOGO):
    """Lee y valida todas las especificaciones. Devuelve {id: especificación}."""
    catalogo = {}
    for archivo in sorted(Path(carpeta).glob("*.json")):
        try:
            especificacion = json.loads(archivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise CatalogoInvalido(f"{archivo.name}: no es un JSON válido ({error})") from error
        if not isinstance(especificacion, dict):
            raise CatalogoInvalido(f"{archivo.name}: debe ser un objeto JSON")
        faltantes = [campo for campo in CAMPOS_OBLIGATORIOS if not especificacion.get(campo)]
        if faltantes:
            raise CatalogoInvalido(f"{archivo.name}: faltan campos obligatorios: {', '.join(faltantes)}")
        if not all(isinstance(c, dict) and c.get("id") and c.get("descripcion") for c in especificacion["criterios"]):
            raise CatalogoInvalido(f"{archivo.name}: cada criterio necesita id y descripcion")
        identificador = especificacion["id"]
        if es_id_libre(identificador):
            raise CatalogoInvalido(f"{archivo.name}: el id {identificador!r} tiene forma de petición libre")
        if identificador in catalogo:
            raise CatalogoInvalido(f"{archivo.name}: el id {identificador!r} está repetido")
        catalogo[identificador] = especificacion
    return catalogo


def cargar_solicitudes(carpeta=CARPETA_SOLICITUDES):
    """Lee las peticiones libres. Un archivo inválido se ignora; sin carpeta, no hay ninguna."""
    solicitudes = {}
    for archivo in sorted(Path(carpeta).glob("*.json")):
        try:
            especificacion = json.loads(archivo.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            logging.getLogger(__name__).warning("Solicitud ilegible: %s", archivo.name)
            continue
        if (isinstance(especificacion, dict)
                and all(especificacion.get(c) for c in CAMPOS_OBLIGATORIOS_LIBRE)
                and isinstance(especificacion["criterios"], list)
                and all(isinstance(c, dict) and c.get("id") and c.get("descripcion")
                        for c in especificacion["criterios"])
                and es_id_libre(especificacion["id"])):
            solicitudes.setdefault(especificacion["id"], especificacion)
        else:
            logging.getLogger(__name__).warning("Solicitud inválida: %s", archivo.name)
    return solicitudes


def crear_servidor(carpeta=CARPETA_CATALOGO, carpeta_solicitudes=CARPETA_SOLICITUDES):
    """Crea el servidor con el catálogo ya validado (si es inválido, falla aquí, al iniciar).

    Las peticiones libres se leen en cada consulta, porque se aprueban mientras el servidor corre.
    """
    catalogo = cargar_catalogo(carpeta)
    servidor = MCPServer("catalogo-especificaciones")

    @servidor.tool()
    def listar_especificaciones() -> list[dict]:
        """Lista las especificaciones del catálogo: id y nombre. Las peticiones libres no se listan."""
        return [{"id": e["id"], "nombre": e["nombre"]} for e in catalogo.values()]

    @servidor.tool()
    def obtener_especificacion(id: str) -> dict:
        """Devuelve la especificación completa con ese id, del catálogo o de una petición libre."""
        if id in catalogo:
            return catalogo[id]
        solicitudes = cargar_solicitudes(carpeta_solicitudes)
        if id in solicitudes:
            return solicitudes[id]
        raise ToolError(f"No existe la especificación {id!r}")

    return servidor


if __name__ == "__main__":
    crear_servidor().run()

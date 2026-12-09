"""Agente revisor: evalúa el resultado contra la especificación (api.md §3 y §4, RN-06)."""
import json

from agentes.cliente_llm import ErrorClienteIA, consultar
from agentes.skills import cargar_skill

VEREDICTOS = ("cumple", "no_cumple", "dudoso")
INTENTOS = 2  # la llamada original más un reintento (RN-06)

ESQUEMA = {
    "type": "object",
    "properties": {
        "veredicto_revisor": {"type": "string", "enum": list(VEREDICTOS)},
        "criterios": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "cubierto": {"type": "boolean"},
                    "prueba": {"type": ["string", "null"]},
                    "comentario": {"type": "string"},
                },
                "required": ["id", "cubierto", "prueba", "comentario"],
                "additionalProperties": False,
            },
        },
        "problemas": {"type": "array", "items": {"type": "string"}},
        "resumen": {"type": "string"},
    },
    "required": ["veredicto_revisor", "criterios", "problemas", "resumen"],
    "additionalProperties": False,
}


def instrucciones():
    """Rol del revisor más su skill."""
    return (
        "Eres el agente revisor de un equipo que genera funciones pequeñas en Python.\n"
        "Evalúas el módulo y sus pruebas contra la especificación y las mediciones.\n\n"
        + cargar_skill("revisor")
    )


def validar_respuesta(respuesta, especificacion):
    """Errores de la respuesta según api.md §4; lista vacía si es válida.

    El esquema asegura la forma; aquí se revisa lo que el esquema no puede:
    exactamente un criterio por cada criterio de la especificación.
    """
    if not isinstance(respuesta, dict):
        return ["La respuesta no es un objeto"]
    errores = []
    faltantes = [campo for campo in ESQUEMA["required"] if campo not in respuesta]
    if faltantes:
        return [f"Faltan campos: {', '.join(faltantes)}"]
    if respuesta["veredicto_revisor"] not in VEREDICTOS:
        errores.append(f"Veredicto no permitido: {respuesta['veredicto_revisor']!r}")
    if not isinstance(respuesta["problemas"], list) or not all(isinstance(p, str) for p in respuesta["problemas"]):
        errores.append("problemas debe ser una lista de textos")
    if not isinstance(respuesta["resumen"], str):
        errores.append("resumen debe ser texto")

    criterios = respuesta["criterios"]
    if not isinstance(criterios, list):
        return errores + ["criterios debe ser una lista"]
    for criterio in criterios:
        if (not isinstance(criterio, dict) or not isinstance(criterio.get("id"), str)
                or not isinstance(criterio.get("cubierto"), bool)
                or not isinstance(criterio.get("prueba"), (str, type(None)))
                or not isinstance(criterio.get("comentario"), str)):
            errores.append(f"Criterio con formato inválido: {criterio!r}")
    ids_respuesta = [c.get("id") for c in criterios if isinstance(c, dict)]
    ids_especificacion = [c["id"] for c in especificacion["criterios"]]
    if sorted(ids_respuesta) != sorted(ids_especificacion):
        errores.append(f"Criterios esperados {ids_especificacion}, recibidos {ids_respuesta}")
    return errores


def revisar(especificacion, codigo, pruebas, mediciones):
    """Devuelve (respuesta válida o None, llamadas hechas).

    Si la respuesta es inválida o Claude falla, repite la llamada una vez.
    Si vuelve a fallar devuelve None: el control de calidad lo envía a
    revisión humana (RN-06).
    """
    mensaje = json.dumps(
        {"especificacion": especificacion, "codigo": codigo, "pruebas": pruebas, "mediciones": mediciones},
        ensure_ascii=False,
        indent=2,
    )
    for intento in range(1, INTENTOS + 1):
        try:
            respuesta = consultar(instrucciones(), mensaje, ESQUEMA)
        except ErrorClienteIA:
            continue
        if not validar_respuesta(respuesta, especificacion):
            return respuesta, intento
    return None, INTENTOS

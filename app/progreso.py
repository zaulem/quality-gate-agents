"""Avance de una ejecución: barra de progreso y lista de etapas (architecture.md D6).

Lo usan las páginas Generar y Experimento. Cada página guarda su estado con un
prefijo propio en la sesión, para que una no pise el resultado de la otra.
"""
import streamlit as st

from app import detalle
from nucleo import base_datos, orquestador

# Etapas de cada modo y el comienzo de los mensajes del orquestador que las abren.
ETAPAS = {
    "con_controles": [
        ("Especificación", ("Obteniendo la especificación",)),
        ("Planificador", ("Planificador",)),
        ("Implementador", ("Implementador",)),
        ("Pruebas y cobertura", ("Ejecutando las pruebas",)),
        ("Pruebas de mutación", ("Preparando las pruebas de mutación", "Pruebas de mutación")),
        ("Revisor", ("Revisor",)),
        ("Control de calidad", ("Control de calidad",)),
        ("Medición final", ("Pruebas ocultas",)),
        ("Guardado", ("Guardando",)),
    ],
    "sin_controles": [
        ("Especificación", ("Obteniendo la especificación",)),
        ("Planificador", ("Planificador",)),
        ("Implementador", ("Implementador",)),
        ("Medición final", ("Pruebas ocultas",)),
        ("Guardado", ("Guardando",)),
    ],
}
ICONOS = {"pendiente": "○", "en_curso": "⏳", "hecha": "✅", "omitida": "⏭️", "fallida": "❌"}
NOTAS = {"omitida": " — no hizo falta: ya había motivo de rechazo", "fallida": " — falló"}
AVISO = ("Ejecutando… puede tardar uno o dos minutos. No cambies de página ni pulses otros controles "
         "hasta que termine: la ejecución se interrumpiría.")

ESTADO = st.session_state


def limpiar(prefijo=""):
    """Borra el resultado anterior antes de una ejecución nueva."""
    for clave in ("etapas", "ultima_ejecucion", "error"):
        ESTADO.pop(prefijo + clave, None)


def _lista(etapas):
    return "  \n".join(f"{ICONOS[estado]} {nombre}{NOTAS.get(estado, '')}" for nombre, estado in etapas)


def _marcar_fallida(etapas):
    """La etapa en curso falló; si aún no empezaba ninguna, falló la primera pendiente."""
    for estado in ("en_curso", "pendiente"):
        for etapa in etapas:
            if etapa[1] == estado:
                etapa[1] = "fallida"
                return


def _etapa_de(texto, modo):
    for indice, (_, comienzos) in enumerate(ETAPAS[modo]):
        if texto.startswith(comienzos):
            return indice
    return None


def correr(especificacion_id, modo, prefijo=""):
    """Ejecuta el flujo mostrando la barra y la lista de etapas; deja el resultado en la sesión."""
    st.warning(AVISO)
    etapas = [[nombre, "pendiente"] for nombre, _ in ETAPAS[modo]]
    ESTADO[prefijo + "etapas"] = etapas
    lugar = st.empty()

    def dibujar(texto):
        terminadas = sum(estado in ("hecha", "omitida") for _, estado in etapas)
        with lugar.container(border=True):
            st.progress(terminadas / len(etapas), text=texto)
            st.markdown(_lista(etapas))

    def al_avanzar(texto):
        if texto.startswith("La ejecución terminó con error"):
            _marcar_fallida(etapas)
        indice = _etapa_de(texto, modo)
        if indice is not None and etapas[indice][1] == "pendiente":
            for anterior in etapas[:indice]:
                anterior[1] = {"pendiente": "omitida", "en_curso": "hecha"}.get(anterior[1], anterior[1])
            etapas[indice][1] = "en_curso"
        dibujar(texto)

    dibujar("Iniciando la ejecución…")
    try:
        ejecucion = orquestador.ejecutar(especificacion_id, modo, al_avanzar=al_avanzar)
    except Exception as error:  # el error se muestra en la página en vez de romperla
        _marcar_fallida(etapas)
        ESTADO[prefijo + "error"] = str(error)
        return
    for etapa in etapas:
        if etapa[1] == "en_curso":
            etapa[1] = "hecha"
    ESTADO[prefijo + "ultima_ejecucion"] = ejecucion["id"]


def mostrar_resultado(prefijo="", con_ocultas=False):
    """Muestra el error, las etapas y el detalle de la última ejecución. Devuelve la ejecución o None."""
    if prefijo + "error" in ESTADO:
        st.error(f"La ejecución no pudo completarse: {ESTADO[prefijo + 'error']}")
    if prefijo + "etapas" in ESTADO:
        with st.container(border=True):
            st.markdown(_lista(ESTADO[prefijo + "etapas"]))
    if prefijo + "ultima_ejecucion" not in ESTADO:
        return None
    ejecucion = base_datos.obtener_ejecucion(ESTADO[prefijo + "ultima_ejecucion"])
    detalle.mostrar(ejecucion, con_ocultas=con_ocultas)
    return ejecucion

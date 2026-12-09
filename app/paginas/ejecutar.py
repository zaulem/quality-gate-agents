"""Página Ejecutar: elegir especificación y modo, ver el avance y el resultado."""
import streamlit as st

from app import catalogo, detalle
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
        ("Medición para la comparación", ("Pruebas ocultas",)),
        ("Guardado", ("Guardando",)),
    ],
    "sin_controles": [
        ("Especificación", ("Obteniendo la especificación",)),
        ("Planificador", ("Planificador",)),
        ("Implementador", ("Implementador",)),
        ("Medición para la comparación", ("Pruebas ocultas",)),
        ("Guardado", ("Guardando",)),
    ],
}
ICONOS = {"pendiente": "○", "en_curso": "⏳", "hecha": "✅", "omitida": "⏭️", "fallida": "❌"}
NOTAS = {"omitida": " — no hizo falta: ya había motivo de rechazo", "fallida": " — falló"}

ESTADO = st.session_state
ESTADO.setdefault("ejecutando", False)
ocupado = ESTADO.ejecutando


def _iniciar():
    ESTADO.ejecutando = True
    ESTADO.pop("etapas", None)
    ESTADO.pop("ultima_ejecucion", None)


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


def _correr(especificacion_id, modo):
    """Ejecuta el flujo mostrando una barra de progreso y la lista de etapas."""
    etapas = [[nombre, "pendiente"] for nombre, _ in ETAPAS[modo]]
    ESTADO.etapas = etapas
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
        ESTADO.error = str(error)
        return
    for etapa in etapas:
        if etapa[1] == "en_curso":
            etapa[1] = "hecha"
    ESTADO.ultima_ejecucion = ejecucion["id"]


st.header("Ejecutar")
try:
    lista = catalogo.especificaciones()
except Exception as error:
    st.error(f"No se pudo leer el catálogo del servidor MCP: {error}")
    st.stop()

nombres = {e["id"]: e["nombre"] for e in lista}
especificacion_id = st.selectbox(
    "Especificación", list(nombres), key="especificacion_id",
    format_func=lambda i: f"{nombres[i]} ({i})", disabled=ocupado,
)
especificacion = catalogo.especificacion(especificacion_id)
with st.expander("Ver la especificación"):
    st.markdown(especificacion["descripcion"])
    st.code(especificacion["firma"], language="python")
    st.markdown("**Criterios de aceptación**")
    for criterio in especificacion["criterios"]:
        st.markdown(f"- **{criterio['id']}** — {criterio['descripcion']}")

modo = st.radio("Modo", list(detalle.MODOS), key="modo", format_func=detalle.MODOS.get, horizontal=True,
                disabled=ocupado)
st.caption("**Con controles:** el código pasa por pruebas, cobertura, mutación, revisor y reglas antes de "
           "aceptarse. **Sin controles:** se acepta tal cual, como cuando se copia lo que responde la IA. "
           "Ejecutar los dos modos permite medir en la página Comparación si los controles valen lo que cuestan.")
st.button("Ejecutar", type="primary", icon=":material/play_arrow:", disabled=ocupado, on_click=_iniciar)

if ocupado:
    st.warning("Ejecutando… puede tardar uno o dos minutos. No cambies de página ni pulses otros controles "
               "hasta que termine: la ejecución se interrumpiría.")
    try:
        _correr(especificacion_id, modo)
    finally:
        ESTADO.ejecutando = False
    st.rerun()

if "error" in ESTADO:
    st.error(f"La ejecución no pudo completarse: {ESTADO.pop('error')}")
if "etapas" in ESTADO:
    with st.container(border=True):
        st.markdown(_lista(ESTADO.etapas))
if "ultima_ejecucion" in ESTADO:
    detalle.mostrar(base_datos.obtener_ejecucion(ESTADO.ultima_ejecucion))

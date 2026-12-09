"""Página Ejecutar: elegir especificación y modo, ver el avance y el resultado."""
import streamlit as st

from app import catalogo, detalle
from nucleo import base_datos, orquestador

ESTADO = st.session_state
ESTADO.setdefault("ejecutando", False)
ESTADO.setdefault("avance", [])
ocupado = ESTADO.ejecutando


def _iniciar():
    ESTADO.ejecutando = True
    ESTADO.avance = []
    ESTADO.pop("ultima_ejecucion", None)


def _correr(especificacion_id, modo):
    """Ejecuta el flujo mostrando la etapa en curso; guarda el avance para después del rerun."""
    with st.status("Iniciando la ejecución…", expanded=True) as caja:
        linea_mutacion = None

        def al_avanzar(texto):
            nonlocal linea_mutacion
            if texto.startswith("Pruebas de mutación:"):
                # Una sola línea que se actualiza, en vez de una por mutante.
                if linea_mutacion is None:
                    linea_mutacion = st.empty()
                    ESTADO.avance.append(texto)
                ESTADO.avance[-1] = texto
                linea_mutacion.markdown(f"🧬 {texto}")
            else:
                ESTADO.avance.append(texto)
                st.markdown(f"• {texto}")
            caja.update(label=texto)

        try:
            ejecucion = orquestador.ejecutar(especificacion_id, modo, al_avanzar=al_avanzar)
        except Exception as error:  # el error se muestra en la página en vez de romperla
            caja.update(label="La ejecución no pudo completarse", state="error")
            ESTADO.error = str(error)
            return
        caja.update(label="Ejecución terminada", state="complete", expanded=False)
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

modo = st.radio(
    "Modo", list(detalle.MODOS), key="modo", format_func=detalle.MODOS.get, horizontal=True, disabled=ocupado,
    help="Sin controles, el código se acepta tal cual. Con controles, pasa por pruebas, cobertura, "
         "mutación, revisor y control de calidad. Los dos modos se comparan en la página Comparación.",
)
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
if ESTADO.avance:
    with st.status("Ejecución terminada", state="complete"):
        for texto in ESTADO.avance:
            st.markdown(f"• {texto}")
if "ultima_ejecucion" in ESTADO:
    detalle.mostrar(base_datos.obtener_ejecucion(ESTADO.ultima_ejecucion))

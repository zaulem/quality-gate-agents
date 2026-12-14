"""Página Experimento: el catálogo con sus dos modos, para la comparación (RN-08)."""
import streamlit as st

from app import catalogo, detalle, progreso

ESTADO = st.session_state
ESTADO.setdefault("ejecutando", False)
ocupado = ESTADO.ejecutando


def _iniciar():
    ESTADO.ejecutando = True
    progreso.limpiar()


st.header("Experimento")
st.markdown("Las funciones del catálogo tienen **pruebas ocultas** escritas de antemano. Ejecutarlas con y sin "
            "controles es lo que permite medir, en la página Comparación, si los controles valen lo que cuestan.")
try:
    lista = catalogo.especificaciones()
except Exception as error:
    st.error(f"No se pudo leer el catálogo del servidor MCP: {error}")
    st.stop()

nombres = {e["id"]: e["nombre"] for e in lista}
especificacion_id = st.selectbox(
    "Especificación", list(nombres), key="especificacion_id",
    format_func=lambda i: f"{nombres[i]} ({i})", disabled=ocupado,
    on_change=progreso.limpiar,  # el resultado anterior no corresponde a la nueva elección (AC70)
)
especificacion = catalogo.especificacion(especificacion_id)
with st.expander("Ver la especificación"):
    st.markdown(especificacion["descripcion"])
    st.code(especificacion["firma"], language="python")
    st.markdown("**Criterios de aceptación**")
    for criterio in especificacion["criterios"]:
        st.markdown(f"- **{criterio['id']}** — {criterio['descripcion']}")

modo = st.radio("Modo", list(detalle.MODOS), key="modo", format_func=detalle.MODOS.get, horizontal=True,
                disabled=ocupado, on_change=progreso.limpiar)
st.caption("**Con controles:** el código pasa por pruebas, cobertura, mutación, revisor y reglas antes de "
           "aceptarse. **Sin controles:** se acepta tal cual, como cuando se copia lo que responde la IA.")
st.button("Ejecutar", type="primary", icon=":material/play_arrow:", disabled=ocupado, on_click=_iniciar)

if ocupado:
    try:
        progreso.correr(especificacion_id, modo)
    finally:
        ESTADO.ejecutando = False
    st.rerun()

progreso.mostrar_resultado()

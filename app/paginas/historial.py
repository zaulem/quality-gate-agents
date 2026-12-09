"""Página Historial: todas las ejecuciones y el detalle de la elegida (RN-07)."""
import streamlit as st

from app import detalle
from nucleo import base_datos

VEREDICTOS = {"aceptado": "✔ aceptado", "rechazado": "✖ rechazado", "revision_humana": "⚠ revisión humana"}

st.header("Historial")
ejecuciones = base_datos.listar_ejecuciones()
if not ejecuciones:
    st.info("Aún no hay ejecuciones. Ve a la página Ejecutar para crear la primera.")
    st.stop()

if st.toggle("Solo pendientes de revisión humana", key="solo_pendientes"):
    ejecuciones = [
        e for e in ejecuciones
        if e["veredicto"] == "revision_humana" and base_datos.obtener_ejecucion(e["id"])["decision_humana"] is None
    ]
    if not ejecuciones:
        st.success("No hay ejecuciones pendientes de revisión humana.")
        st.stop()

st.dataframe(
    [{
        "ID": e["id"],
        "Fecha": e["fecha"].replace("T", " "),
        "Especificación": e["especificacion_id"],
        "Modo": detalle.MODOS[e["modo"]],
        "Resultado": "● error" if e["estado"] == "error" else VEREDICTOS[e["veredicto"]],
        "Duración (s)": e["duracion_segundos"],
        "Ocultas fallidas": "—" if e["ocultas_total"] is None else f"{e['ocultas_fallidas']} de {e['ocultas_total']}",
    } for e in ejecuciones],
    hide_index=True,
)

por_id = {e["id"]: e for e in ejecuciones}
elegida = st.selectbox("Ver el detalle de", list(por_id), key="ejecucion_elegida",
                       format_func=lambda i: detalle.titulo(por_id[i]))
detalle.mostrar(base_datos.obtener_ejecucion(elegida))

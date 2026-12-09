"""Página Comparación: con controles frente a sin controles (RN-08)."""
import streamlit as st

from app import detalle
from nucleo import base_datos, metricas

CORRIDAS_MINIMAS = 3  # por especificación y por modo; la IA no responde igual cada vez

st.header("Comparación")
st.markdown("Misma especificación y mismo modelo; la única diferencia son los controles.")
ejecuciones = base_datos.listar_ejecuciones()
if not ejecuciones:
    st.info("Aún no hay ejecuciones para comparar.")
    st.stop()

especificaciones = sorted({e["especificacion_id"] for e in ejecuciones})
filtro = st.selectbox("Especificación", ["Todas", *especificaciones], key="filtro_comparacion")
if filtro != "Todas":
    ejecuciones = [e for e in ejecuciones if e["especificacion_id"] == filtro]


def _valor(numero, sufijo=""):
    return "—" if numero is None else f"{numero}{sufijo}"


columnas = st.columns(2)
for columna, resumen in zip(columnas, metricas.comparar(ejecuciones)):
    with columna, st.container(border=True):
        st.subheader(detalle.MODOS[resumen["modo"]].capitalize())
        izquierda, derecha = st.columns(2)
        izquierda.metric("Ejecuciones", resumen["ejecuciones"])
        derecha.metric("Defectos escapados", resumen["defectos_escapados"],
                       help="Código aceptado que falla al menos una prueba oculta.")
        izquierda.metric("Rechazos de código correcto", resumen["rechazos_codigo_correcto"],
                         help="Código rechazado que pasa todas las pruebas ocultas: el costo de los controles.")
        derecha.metric("Revisión humana", _valor(resumen["revision_humana_porcentaje"], " %"))
        izquierda.metric("Duración promedio", _valor(resumen["duracion_promedio"], " s"))
        derecha.metric("Llamadas promedio", _valor(resumen["llamadas_promedio"]))
        st.caption(f"Ejecuciones con error (fuera de la comparación, RN-10): {resumen['ejecuciones_fallidas']}")

conteo = {}
for e in ejecuciones:
    if e["estado"] == "completada":
        clave = (e["especificacion_id"], e["modo"])
        conteo[clave] = conteo.get(clave, 0) + 1
if not conteo or min(conteo.values()) < CORRIDAS_MINIMAS or len(conteo) < 2 * len({c[0] for c in conteo}):
    st.warning(f"Pocas corridas: para que la comparación valga, cada especificación necesita al menos "
               f"{CORRIDAS_MINIMAS} ejecuciones completadas por modo, porque la IA no responde igual cada vez.")

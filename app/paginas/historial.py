"""Página Historial: todas las ejecuciones y el detalle de la elegida (RN-07)."""
import streamlit as st

from app import detalle
from nucleo import base_datos
from nucleo.solicitudes import es_libre

RESULTADOS = {"aceptado": "✔ aceptado", "rechazado": "✖ rechazado", "revision_humana": "⚠ revisión humana",
              "error": "● error"}
TODAS = "Todas"
ALTURA_TABLA = 320  # unas 8 filas; el resto se ve con el scroll de la tabla

ESTADO = st.session_state


def _resultado(ejecucion):
    return "error" if ejecucion["estado"] == "error" else ejecucion["veredicto"]


st.header("Historial")
st.markdown("Registro de todas las ejecuciones, de la más reciente a la más antigua. "
            "Los identificadores con «libre» son funciones creadas desde la página Generar: "
            "no tienen pruebas ocultas y no entran en la Comparación.")
ejecuciones = base_datos.listar_ejecuciones()  # de la más reciente a la más antigua
if not ejecuciones:
    st.info("Aún no hay ejecuciones. Ve a la página Generar para crear la primera.")
    st.stop()

# La Comparación puede mandar aquí una ejecución concreta: se quitan los filtros para que se vea.
if "ir_a_ejecucion" in ESTADO:
    ESTADO.ejecucion_elegida = ESTADO.pop("ir_a_ejecucion")
    ESTADO.update(filtro_especificacion=TODAS, filtro_modo=TODAS, filtro_resultado=TODAS, solo_pendientes=False)

especificacion, modo, resultado = st.columns(3)
filtro_especificacion = especificacion.selectbox(
    "Especificación", [TODAS, *sorted({e["especificacion_id"] for e in ejecuciones})], key="filtro_especificacion")
filtro_modo = modo.selectbox("Modo", [TODAS, *detalle.MODOS], key="filtro_modo",
                             format_func=lambda m: detalle.MODOS.get(m, m))
filtro_resultado = resultado.selectbox("Resultado", [TODAS, *RESULTADOS], key="filtro_resultado",
                                       format_func=lambda r: RESULTADOS.get(r, r))
solo_pendientes = st.toggle("Solo pendientes de revisión humana", key="solo_pendientes")

ejecuciones = [
    e for e in ejecuciones
    if filtro_especificacion in (TODAS, e["especificacion_id"])
    and filtro_modo in (TODAS, e["modo"])
    and filtro_resultado in (TODAS, _resultado(e))
    and (not solo_pendientes or (e["veredicto"] == "revision_humana"
                                 and base_datos.obtener_ejecucion(e["id"])["decision_humana"] is None))
]
if not ejecuciones:
    st.info("Ninguna ejecución coincide con los filtros.")
    st.stop()

st.dataframe(
    [{
        "ID": e["id"],
        "Fecha": e["fecha"].replace("T", " "),
        "Especificación": e["especificacion_id"],
        "Función": detalle.nombre(e) if e.get("especificacion") else "—",
        "Modo": detalle.MODOS[e["modo"]],
        "Resultado": RESULTADOS[_resultado(e)],
        "Duración (s)": e["duracion_segundos"],
        "Pruebas ocultas que fallan": "fuera de la comparación" if es_libre(e["especificacion_id"])
        else "—" if e["ocultas_total"] is None else f"{e['ocultas_fallidas']} de {e['ocultas_total']}",
    } for e in ejecuciones],
    hide_index=True,
    height=min(ALTURA_TABLA, 38 + 35 * len(ejecuciones)),
)

por_id = {e["id"]: e for e in ejecuciones}
if ESTADO.get("ejecucion_elegida") not in por_id:
    ESTADO.pop("ejecucion_elegida", None)
elegida = st.selectbox("Ver el detalle de", list(por_id), key="ejecucion_elegida",
                       format_func=lambda i: detalle.etiqueta(por_id[i]))
detalle.mostrar(base_datos.obtener_ejecucion(elegida), con_ocultas=True)

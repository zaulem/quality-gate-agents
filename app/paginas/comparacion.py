"""Página Comparación: con controles frente a sin controles (RN-08)."""
import streamlit as st

from agentes.cliente_llm import MODELO
from app import detalle
from nucleo import base_datos, metricas
from nucleo.solicitudes import es_libre

CORRIDAS_MINIMAS = 3  # por especificación y por modo; la IA no responde igual cada vez
TODAS = "Todas"
COMO_LEER = """
**Qué se compara.** La misma especificación se ejecuta de dos formas:
- **Sin controles:** el código de la IA se acepta tal cual, como hace la mayoría.
- **Con controles:** el código pasa por pruebas, cobertura, mutación, revisor y reglas antes de aceptarse.

**Con qué se mide.** Cada especificación del catálogo tiene **pruebas ocultas**, escritas aparte, que ningún
agente ve ni influyen en el veredicto. Son el examen final: dicen si el código aceptado era de verdad correcto.
Por eso solo cuentan las funciones del catálogo: las creadas en Generar (identificadores con «libre») no tienen
pruebas ocultas y quedan fuera.

**Qué significa cada número.**
- **Defectos escapados:** código aceptado que falla alguna prueba oculta. Es lo que los controles deberían evitar.
- **Rechazos de código correcto:** código rechazado que pasa todas las pruebas ocultas. Es una falsa alarma,
  el costo de ser estrictos.
- **Duración y consultas a la IA:** lo que cuesta cada ejecución.

**La pregunta que responde:** ¿se puede acelerar con IA sin sacrificar calidad? Si con controles escapan menos
defectos, los controles valen lo que cuestan. Si los dos modos empatan, el valor de los controles está en la
evidencia que dejan (cobertura, mutación y criterios cubiertos), y su costo es el que muestra la tabla.
"""

ESTADO = st.session_state


def _valor(numero, sufijo=""):
    return "—" if numero is None else f"{numero}{sufijo}"


def _cantidad(numero, singular, plural):
    return f"**{numero}** {singular if numero == 1 else plural}"


def _diferencia(con, sin):
    """Cuánto más (o menos) cuesta con controles, en porcentaje."""
    if not con or not sin:
        return None
    porcentaje = round((con / sin - 1) * 100)
    return f"{porcentaje:+d} %".replace("-", "−")


def _conclusion(con, sin):
    if not con["ejecuciones"] or not sin["ejecuciones"]:
        return None
    texto = (f"En {con['ejecuciones'] + sin['ejecuciones']} ejecuciones completadas, defectos escapados: "
             f"**{sin['defectos_escapados']}** sin controles y **{con['defectos_escapados']}** con controles.")
    tiempo = _diferencia(con["duracion_promedio"], sin["duracion_promedio"])
    consultas = _diferencia(con["llamadas_promedio"], sin["llamadas_promedio"])
    if tiempo and consultas:
        texto += (f" Los controles costaron **{tiempo}** de tiempo y **{consultas}** de consultas a la IA, "
                  f"y rechazaron {_cantidad(con['rechazos_codigo_correcto'], 'código correcto', 'códigos correctos')}.")
    return texto


def _ver_en_historial(ejecucion_id):
    ESTADO.ir_a_ejecucion = ejecucion_id


st.header("Comparación")
st.markdown(f"Misma especificación y mismo modelo (**{MODELO}**); la única diferencia son los controles.")
with st.expander("Cómo leer esta comparación"):
    st.markdown(COMO_LEER)

# Solo el catálogo: las peticiones libres no tienen pruebas ocultas (RN-08, RN-11).
del_catalogo = [e for e in base_datos.listar_ejecuciones() if not es_libre(e["especificacion_id"])]
# Y solo el modelo configurado, para no mezclar modelos en los promedios (RN-08, AC69).
ejecuciones = [e for e in del_catalogo if e["modelo"] == MODELO]
otros_modelos = len(del_catalogo) - len(ejecuciones)
if otros_modelos:
    st.caption(f"{otros_modelos} ejecuciones de otros modelos no se incluyen; siguen en el Historial.")
if not ejecuciones:
    st.info("Aún no hay ejecuciones del catálogo para comparar. Se crean en la página Experimento.")
    st.stop()

especificaciones = sorted({e["especificacion_id"] for e in ejecuciones})
filtro = st.selectbox("Especificación", [TODAS, *especificaciones], key="filtro_comparacion")
if filtro != TODAS:
    ejecuciones = [e for e in ejecuciones if e["especificacion_id"] == filtro]

con, sin = metricas.comparar(ejecuciones)
conclusion = _conclusion(con, sin)
if conclusion:
    st.success(conclusion, icon=":material/insights:")
else:
    st.info("Para sacar una conclusión hacen falta ejecuciones completadas en los dos modos.")

for columna, resumen in zip(st.columns(2), (con, sin)):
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
        derecha.metric("Consultas a la IA (promedio)", _valor(resumen["llamadas_promedio"]),
                       help=detalle.AYUDA_CONSULTAS)
        st.caption(f"Ejecuciones con error (fuera de la comparación, RN-10): {resumen['ejecuciones_fallidas']}")

st.subheader("Por especificación")
filas = []
for especificacion in sorted({e["especificacion_id"] for e in ejecuciones}):
    for resumen in metricas.comparar([e for e in ejecuciones if e["especificacion_id"] == especificacion]):
        filas.append({
            "Especificación": especificacion,
            "Modo": detalle.MODOS[resumen["modo"]],
            "Ejecuciones": resumen["ejecuciones"],
            "Defectos escapados": resumen["defectos_escapados"],
            "Rechazos de código correcto": resumen["rechazos_codigo_correcto"],
            "Revisión humana (%)": resumen["revision_humana_porcentaje"],
            "Duración promedio (s)": resumen["duracion_promedio"],
            "Consultas promedio": resumen["llamadas_promedio"],
        })
st.dataframe(filas, hide_index=True)

conteo = {(f["Especificación"], f["Modo"]): f["Ejecuciones"] for f in filas}
if min(conteo.values()) < CORRIDAS_MINIMAS:
    st.warning(f"Pocas corridas: para que la comparación valga, cada especificación necesita al menos "
               f"{CORRIDAS_MINIMAS} ejecuciones completadas por modo, porque la IA no responde igual cada vez.")
if len(set(conteo.values())) > 1:
    st.warning("Corridas desbalanceadas: no todas las especificaciones tienen la misma cantidad de ejecuciones "
               "en cada modo, y eso inclina los promedios. Revisa la columna Ejecuciones de la tabla.")

problematicas = [e for e in ejecuciones if e["estado"] == "completada"
                 and (metricas.es_defecto_escapado(e) or metricas.es_rechazo_de_codigo_correcto(e))]
st.subheader("Ejecuciones a revisar")
if not problematicas:
    st.caption("Ninguna: no hubo defectos escapados ni rechazos de código correcto.")
for ejecucion in problematicas:
    tipo = "Defecto escapado" if metricas.es_defecto_escapado(ejecucion) else "Rechazo de código correcto"
    texto, boton = st.columns([4, 1], vertical_alignment="center")
    texto.markdown(f"**{tipo}** · {detalle.titulo(ejecucion)}")
    if boton.button("Ver detalle", key=f"ver_{ejecucion['id']}", on_click=_ver_en_historial,
                    args=(ejecucion["id"],)):
        st.switch_page("paginas/historial.py")

"""Detalle de una ejecución y formulario de revisión humana (RN-07).

Se usa en Generar y Experimento (al terminar) y en el Historial.
"""
import streamlit as st

from app.estilos import insignia
from nucleo import orquestador
from nucleo.solicitudes import es_libre

MODOS = {"con_controles": "con controles", "sin_controles": "sin controles"}
RESULTADOS = {"cumple": "✔ cumple", "no_cumple": "✖ no cumple", "no_aplica": "— no aplica"}
AYUDA_CONSULTAS = ("Cuántas veces se le pidió una respuesta a la IA: planificador, implementador y, con "
                   "controles, revisor. Es la medida de costo de la ejecución.")


def nombre(ejecucion):
    """Nombre legible de la función, de la copia de la especificación; si no hay copia, el id."""
    copia = ejecucion.get("especificacion")
    return copia["nombre"] if copia else ejecucion["especificacion_id"]


def etiqueta(ejecucion):
    """Título más el nombre de la función, para elegir una ejecución en una lista."""
    return f"{titulo(ejecucion)} · {nombre(ejecucion)}"


def titulo(ejecucion):
    return (f"Ejecución {ejecucion['id']} · {ejecucion['especificacion_id']} · "
            f"{MODOS[ejecucion['modo']]} · {ejecucion['fecha'].replace('T', ' ')}")


def _porcentaje(valor):
    return "no medida" if valor is None else f"{valor:.1f} %"


def _metricas(ejecucion):
    columnas = st.columns(5)
    if ejecucion["pruebas_total"] is not None:
        pasaron = ejecucion["pruebas_total"] - ejecucion["pruebas_fallidas"]
        columnas[0].metric("Pruebas que pasan", f"{pasaron} de {ejecucion['pruebas_total']}")
        columnas[1].metric("Cobertura", _porcentaje(ejecucion["cobertura"]))
        columnas[2].metric("Mutación", _porcentaje(ejecucion["mutacion"]))
    columnas[3].metric("Consultas a la IA", ejecucion["llamadas_modelo"], help=AYUDA_CONSULTAS)
    columnas[4].metric("Duración", f"{ejecucion['duracion_segundos']:.1f} s")


def _motivos(ejecucion):
    if ejecucion["estado"] == "error":
        st.error(f"No se generó código para evaluar: {ejecucion['motivo_error']}")
        return
    if ejecucion["modo"] == "sin_controles":
        st.info("Sin controles: el código se acepta tal cual, sin pruebas ni revisión (RN-08).")
        return
    fallidas = [r for r in ejecucion["reglas_evaluadas"] if r["resultado"] == "no_cumple"]
    if fallidas:
        st.markdown("**Motivos**")
        for regla in fallidas:
            st.markdown(f"- **{regla['regla']}** — {regla['detalle']}")
    else:
        st.success("Se cumplen todas las reglas del control de calidad.")


def _revisor(respuesta):
    if respuesta is None:
        st.info("El revisor no se consultó o no entregó una respuesta válida.")
        return
    st.markdown(f"**Opinión del revisor:** {respuesta['veredicto_revisor']}")
    st.markdown(respuesta["resumen"])
    st.dataframe(
        [{"Criterio": c["id"], "Cubierto": "✔" if c["cubierto"] else "✖", "Prueba": c["prueba"] or "—",
          "Comentario": c["comentario"]} for c in respuesta["criterios"]],
        hide_index=True,
    )
    if respuesta["problemas"]:
        st.markdown("**Observaciones**")
        for problema in respuesta["problemas"]:
            st.markdown(f"- {problema}")


def _especificacion(copia):
    if copia is None:
        st.info("Esta ejecución es anterior a la copia de la especificación: no se guardó qué se pidió.")
        return
    st.markdown(f"**{copia['nombre']}**")
    st.code(copia["firma"], language="python")
    st.markdown(copia["descripcion"])
    for criterio in copia["criterios"]:
        st.markdown(f"- **{criterio['id']}** — {criterio['descripcion']}")


def _pestanas(ejecucion):
    nombres = ["Especificación", "Código", "Pruebas", "Salida de pruebas", "Plan", "Revisor", "Reglas"]
    especificacion, codigo, pruebas, salida, plan, revisor, reglas = st.tabs(nombres)
    with especificacion:
        _especificacion(ejecucion.get("especificacion"))
    with codigo:
        st.code(ejecucion["codigo"] or "Sin código.", language="python")
    with pruebas:
        st.code(ejecucion["pruebas"] or "Sin pruebas.", language="python")
    with salida:
        st.code(ejecucion["salida_pruebas"] or "Las pruebas no se ejecutaron en este modo.", language="text")
    with plan:
        st.markdown(ejecucion["plan"] or "Sin plan.")
    with revisor:
        _revisor(ejecucion["respuesta_revisor"])
    with reglas:
        if ejecucion["reglas_evaluadas"]:
            st.dataframe(
                [{"Regla": r["regla"], "Resultado": RESULTADOS[r["resultado"]], "Detalle": r["detalle"]}
                 for r in ejecucion["reglas_evaluadas"]],
                hide_index=True,
            )
        else:
            st.info("No se evaluaron reglas en esta ejecución.")


def _revision_humana(ejecucion):
    decision = ejecucion["decision_humana"]
    if decision:
        texto = "aprobó" if decision["decision"] == "aprobado" else "rechazó"
        comentario = f": «{decision['comentario']}»" if decision["comentario"] else ""
        st.success(f"{decision['quien']} lo {texto} el {decision['fecha'].replace('T', ' ')}{comentario}")
        return
    st.warning("Ejecución pendiente de revisión humana. Antes de decidir, conviene revisar el código, las pruebas y los motivos.")
    sin_mutacion = any(r["regla"] == "RN-05.11" and r["resultado"] == "no_cumple"
                       for r in ejecucion["reglas_evaluadas"] or [])
    if sin_mutacion:
        st.info("Revisar en la pestaña Pruebas que cada regla tenga una prueba que compruebe un resultado concreto.")
    with st.form(f"decision_{ejecucion['id']}"):
        quien = st.text_input("Quién decide :small[(ingrese su nombre o correo)]")
        eleccion = st.radio("Decisión", ["Aprobar", "Rechazar"], horizontal=True)
        comentario = st.text_area("Comentario (opcional)")
        if st.form_submit_button("Guardar decisión", type="primary"):
            if not quien.strip():
                st.error("Falta indicar quién toma la decisión.")
                return
            orquestador.registrar_decision(
                ejecucion["id"], "aprobado" if eleccion == "Aprobar" else "rechazado",
                quien.strip(), comentario.strip() or None,
            )
            st.rerun()


def _ocultas(ejecucion):
    """Pruebas ocultas: la vara de medir de la comparación (RN-03), nunca del veredicto."""
    fallidas, total = ejecucion["ocultas_fallidas"], ejecucion["ocultas_total"]
    texto = (f"**Pruebas ocultas: {total - fallidas} de {total} pasan.** Son pruebas escritas aparte que "
             "ningún agente ve. No cambian el veredicto: sirven para saber, en la Comparación, si el código "
             "aceptado era de verdad correcto.")
    if fallidas and ejecucion["veredicto"] == "aceptado":
        st.warning(texto + " Este código se aceptó pero falla alguna: es un **defecto escapado**.")
    elif not fallidas and ejecucion["veredicto"] == "rechazado":
        st.info(texto + " Este código se rechazó pero las pasa todas: es un **rechazo de código correcto**.")
    else:
        st.info(texto)


def mostrar(ejecucion, con_ocultas=False):
    """Dibuja el detalle completo de una ejecución, como la devuelve obtener_ejecucion.

    Las pruebas ocultas solo se muestran donde se pide (Historial), porque no influyen
    en el veredicto (architecture.md D6).
    """
    with st.container(border=True):
        st.subheader(titulo(ejecucion))
        if ejecucion.get("especificacion"):
            st.markdown(f"**{nombre(ejecucion)}**")
        insignia(ejecucion)
        _motivos(ejecucion)
        _metricas(ejecucion)
        if ejecucion["mutantes_sobrevivientes"]:
            st.markdown("**Mutantes sobrevivientes** (cambios que ninguna prueba detectó)")
            for sobreviviente in ejecucion["mutantes_sobrevivientes"]:
                st.markdown(f"- `{sobreviviente}`")
        if ejecucion["estado"] == "completada":
            _pestanas(ejecucion)
        if con_ocultas and es_libre(ejecucion["especificacion_id"]):
            st.caption("Petición libre: no tiene pruebas ocultas, así que queda **fuera de la comparación**. "
                       "La evidencia de calidad es la de los controles.")
        elif con_ocultas and ejecucion["ocultas_total"] is not None:
            _ocultas(ejecucion)
        if ejecucion["veredicto"] == "revision_humana":
            st.divider()
            st.markdown("### Revisión humana")
            _revision_humana(ejecucion)

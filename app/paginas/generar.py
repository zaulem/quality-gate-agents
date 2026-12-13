"""Página Generar: pedir una función nueva, aprobar su especificación y generarla (RN-11, D7)."""
import streamlit as st

from app import progreso
from nucleo import solicitudes

PREFIJO = "gen_"
MODO = "con_controles"  # las peticiones libres siempre pasan por los controles (RN-11)

ESTADO = st.session_state
ESTADO.setdefault("gen_fase", "editar")  # editar → ejecutar → resultado
ESTADO.setdefault("gen_reglas", [])  # [{"id": n, "supuesto": bool}]; el texto y la casilla viven en sus widgets
ESTADO.setdefault("gen_siguiente_regla", 1)


def _agregar_regla(texto="", supuesto=False):
    numero = ESTADO.gen_siguiente_regla
    ESTADO.gen_siguiente_regla += 1
    ESTADO.gen_reglas.append({"id": numero, "supuesto": supuesto})
    ESTADO[f"gen_regla_texto_{numero}"] = texto
    ESTADO[f"gen_regla_incluir_{numero}"] = True


def _quitar_regla(numero):
    ESTADO.gen_reglas = [r for r in ESTADO.gen_reglas if r["id"] != numero]


def _borrador():
    """El borrador tal como está en el formulario: solo las reglas marcadas y con texto."""
    reglas = [ESTADO.get(f"gen_regla_texto_{r['id']}", "").strip() for r in ESTADO.gen_reglas
              if ESTADO.get(f"gen_regla_incluir_{r['id']}", True)]
    return {
        "nombre": ESTADO.get("gen_nombre", ""),
        "firma": ESTADO.get("gen_firma", ""),
        "descripcion": ESTADO.get("gen_descripcion", ""),
        "reglas": [r for r in reglas if r],
    }


def _guardar_formulario():
    """Copia el formulario fuera de sus widgets: Streamlit borra el valor de un widget que no se dibuja."""
    ESTADO.gen_copia = {
        "campos": {c: ESTADO.get(c, "") for c in ("gen_nombre", "gen_firma", "gen_descripcion")},
        "reglas": [dict(r, texto=ESTADO.get(f"gen_regla_texto_{r['id']}", ""),
                        incluir=ESTADO.get(f"gen_regla_incluir_{r['id']}", True)) for r in ESTADO.gen_reglas],
    }


def _restaurar_formulario():
    copia = ESTADO.get("gen_copia")
    if not copia:
        return
    ESTADO.update(copia["campos"])
    ESTADO.gen_reglas = [{"id": r["id"], "supuesto": r["supuesto"]} for r in copia["reglas"]]
    for regla in copia["reglas"]:
        ESTADO[f"gen_regla_texto_{regla['id']}"] = regla["texto"]
        ESTADO[f"gen_regla_incluir_{regla['id']}"] = regla["incluir"]


def _aprobar():
    borrador = _borrador()
    errores = solicitudes.validar(borrador)
    if errores:
        ESTADO.gen_errores = errores
        return
    ESTADO.pop("gen_errores", None)
    _guardar_formulario()
    ESTADO.gen_solicitud = solicitudes.guardar(borrador)
    _iniciar_ejecucion()


def _iniciar_ejecucion():
    progreso.limpiar(PREFIJO)
    ESTADO.gen_fase = "ejecutar"


def _ajustar():
    progreso.limpiar(PREFIJO)
    _restaurar_formulario()
    ESTADO.gen_fase = "editar"


def _nueva_peticion():
    progreso.limpiar(PREFIJO)
    for clave in [c for c in ESTADO if str(c).startswith("gen_")]:
        del ESTADO[clave]


def _formulario():
    st.text_input("Nombre de la función", key="gen_nombre", placeholder="Costo de envío por peso")
    st.text_input("Firma", key="gen_firma", placeholder="calcular_envio(peso_kg: float) -> float",
                  help="Nombre de la función, sus parámetros y, si quieres, los tipos. Una sola función.")
    st.text_area("Descripción", key="gen_descripcion", height=90,
                 placeholder="Calcula el costo de un envío según el peso del paquete en kilos.")

    st.markdown("**Reglas** — definen qué es correcto: con ellas se escriben y se revisan las pruebas. "
                "Desmarca las que no apliquen.")
    if not ESTADO.gen_reglas:
        _agregar_regla()
    for regla in ESTADO.gen_reglas:
        numero = regla["id"]
        casilla, texto, quitar = st.columns([0.06, 0.86, 0.08], vertical_alignment="center")
        casilla.checkbox("Incluir", key=f"gen_regla_incluir_{numero}", label_visibility="collapsed")
        texto.text_input("Regla", key=f"gen_regla_texto_{numero}", label_visibility="collapsed",
                         placeholder="Por ejemplo: si el peso es 0 o negativo, lanza ValueError")
        quitar.button("", key=f"gen_quitar_{numero}", icon=":material/delete:", help="Quitar esta regla",
                      on_click=_quitar_regla, args=(numero,))
        if regla["supuesto"]:
            texto.caption("⚠ Valor supuesto por la IA: confírmalo o corrígelo.")
    st.button("Agregar regla", icon=":material/add:", on_click=_agregar_regla)

    for error in ESTADO.get("gen_errores", []):
        st.error(error)
    st.button("Aprobar y generar", type="primary", icon=":material/play_arrow:", on_click=_aprobar)


def _especificacion_aprobada():
    solicitud = ESTADO.gen_solicitud
    with st.expander(f"Especificación aprobada: {solicitud['nombre']} ({solicitud['id']})"):
        st.code(solicitud["firma"], language="python")
        st.markdown(solicitud["descripcion"])
        for criterio in solicitud["criterios"]:
            st.markdown(f"- **{criterio['id']}** — {criterio['descripcion']}")


st.header("Generar")
st.markdown("Describe la función que necesitas y aprueba sus reglas. Tres agentes la escriben con sus pruebas, "
            "y un control de calidad sin IA decide si se acepta, se rechaza o necesita tu revisión.")

if ESTADO.gen_fase == "editar":
    _formulario()
elif ESTADO.gen_fase == "ejecutar":
    _especificacion_aprobada()
    try:
        progreso.correr(ESTADO.gen_solicitud["id"], MODO, prefijo=PREFIJO)
    finally:
        ESTADO.gen_fase = "resultado"
    st.rerun()
else:
    _especificacion_aprobada()
    ejecucion = progreso.mostrar_resultado(prefijo=PREFIJO)
    fallo = ejecucion is None or ejecucion["estado"] == "error" or ejecucion["veredicto"] == "rechazado"
    botones = st.container(horizontal=True)
    if fallo:
        botones.button("Generar de nuevo", icon=":material/refresh:", on_click=_iniciar_ejecucion,
                       help="La misma especificación, desde cero: la IA escribe distinto cada vez.")
        botones.button("Ajustar la especificación", icon=":material/edit:", on_click=_ajustar,
                       help="Vuelve al formulario con tus datos; al aprobar se crea una solicitud nueva.")
    botones.button("Nueva petición", icon=":material/add_circle:", on_click=_nueva_peticion)

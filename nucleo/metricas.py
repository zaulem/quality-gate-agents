"""Métricas de la comparación con y sin controles (business-rules.md RN-08 y RN-10).

Recibe la lista de ejecuciones (como la devuelve base_datos.listar_ejecuciones)
y calcula los números de la comparación. No guarda nada.
"""

from nucleo.solicitudes import es_libre

MODOS = ("con_controles", "sin_controles")


def es_defecto_escapado(ejecucion):
    """RN-08: código aceptado que falla al menos una prueba oculta."""
    return ejecucion["veredicto"] == "aceptado" and (ejecucion["ocultas_fallidas"] or 0) > 0


def es_rechazo_de_codigo_correcto(ejecucion):
    """RN-08: código rechazado que pasa todas las pruebas ocultas (costo de los controles)."""
    return ejecucion["veredicto"] == "rechazado" and ejecucion["ocultas_fallidas"] == 0


def _promedio(valores):
    return round(sum(valores) / len(valores), 1) if valores else None


def resumen_por_modo(ejecuciones, modo):
    """Resumen de un modo. Las ejecuciones con error se cuentan aparte (RN-10).

    Las peticiones libres no tienen pruebas ocultas y no entran en la comparación (RN-08, RN-11).
    """
    del_modo = [e for e in ejecuciones if e["modo"] == modo and not es_libre(e["especificacion_id"])]
    completadas = [e for e in del_modo if e["estado"] == "completada"]
    en_revision = [e for e in completadas if e["veredicto"] == "revision_humana"]
    return {
        "modo": modo,
        "ejecuciones": len(completadas),
        "defectos_escapados": sum(1 for e in completadas if es_defecto_escapado(e)),
        "rechazos_codigo_correcto": sum(1 for e in completadas if es_rechazo_de_codigo_correcto(e)),
        "revision_humana_porcentaje": (
            round(len(en_revision) / len(completadas) * 100, 1) if completadas else None
        ),
        "duracion_promedio": _promedio([e["duracion_segundos"] for e in completadas]),
        "llamadas_promedio": _promedio([e["llamadas_modelo"] for e in completadas]),
        "ejecuciones_fallidas": len(del_modo) - len(completadas),
    }


def comparar(ejecuciones):
    """Resumen de los dos modos, para la comparación final."""
    return [resumen_por_modo(ejecuciones, modo) for modo in MODOS]

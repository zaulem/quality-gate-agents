"""Pruebas de las métricas de la comparación (acceptance-criteria.md AC33, AC40 y AC57)."""
import unittest

from nucleo.metricas import comparar, es_defecto_escapado, es_rechazo_de_codigo_correcto, resumen_por_modo


def ejecucion(modo="con_controles", estado="completada", veredicto="aceptado", ocultas_fallidas=0,
              duracion=40.0, llamadas=3, especificacion_id="tarifa-envio"):
    return {"especificacion_id": especificacion_id, "modo": modo, "estado": estado, "veredicto": veredicto, "ocultas_fallidas": ocultas_fallidas,
            "duracion_segundos": duracion, "llamadas_modelo": llamadas}


class TestMetricas(unittest.TestCase):
    def test_ac33_defecto_escapado(self):
        self.assertTrue(es_defecto_escapado(ejecucion(veredicto="aceptado", ocultas_fallidas=2)))
        self.assertFalse(es_defecto_escapado(ejecucion(veredicto="aceptado", ocultas_fallidas=0)))
        self.assertFalse(es_defecto_escapado(ejecucion(veredicto="rechazado", ocultas_fallidas=2)))
        self.assertFalse(es_defecto_escapado(ejecucion(veredicto="revision_humana", ocultas_fallidas=2)))

    def test_ac40_rechazo_de_codigo_correcto(self):
        self.assertTrue(es_rechazo_de_codigo_correcto(ejecucion(veredicto="rechazado", ocultas_fallidas=0)))
        self.assertFalse(es_rechazo_de_codigo_correcto(ejecucion(veredicto="rechazado", ocultas_fallidas=3)))
        self.assertFalse(es_rechazo_de_codigo_correcto(ejecucion(veredicto="aceptado", ocultas_fallidas=0)))
        # Sin pruebas ocultas no se sabe si el código era correcto.
        self.assertFalse(es_rechazo_de_codigo_correcto(ejecucion(veredicto="rechazado", ocultas_fallidas=None)))

    def test_ac33_resumen_con_controles(self):
        ejecuciones = [
            ejecucion(veredicto="aceptado", ocultas_fallidas=1, duracion=30.0, llamadas=3),
            ejecucion(veredicto="rechazado", ocultas_fallidas=4, duracion=50.0, llamadas=3),
            ejecucion(veredicto="revision_humana", ocultas_fallidas=2, duracion=40.0, llamadas=4),
            ejecucion(veredicto="aceptado", ocultas_fallidas=0, duracion=40.0, llamadas=3),
        ]
        resumen = resumen_por_modo(ejecuciones, "con_controles")
        self.assertEqual(resumen["ejecuciones"], 4)
        self.assertEqual(resumen["defectos_escapados"], 1)
        self.assertEqual(resumen["rechazos_codigo_correcto"], 0)
        self.assertEqual(resumen["revision_humana_porcentaje"], 25.0)
        self.assertEqual(resumen["duracion_promedio"], 40.0)
        self.assertEqual(resumen["llamadas_promedio"], 3.2)

    def test_ac40_resumen_cuenta_los_rechazos_de_codigo_correcto(self):
        ejecuciones = [ejecucion(veredicto="rechazado", ocultas_fallidas=n) for n in (0, 0, 2)]
        self.assertEqual(resumen_por_modo(ejecuciones, "con_controles")["rechazos_codigo_correcto"], 2)

    def test_ac33_sin_controles_todo_fallo_es_escapado(self):
        ejecuciones = [ejecucion(modo="sin_controles", ocultas_fallidas=n) for n in (0, 1, 3)]
        self.assertEqual(resumen_por_modo(ejecuciones, "sin_controles")["defectos_escapados"], 2)

    def test_ac33_excluye_las_ejecuciones_con_error(self):
        ejecuciones = [
            ejecucion(ocultas_fallidas=1),
            ejecucion(estado="error", veredicto=None, ocultas_fallidas=None, duracion=5.0, llamadas=1),
        ]
        resumen = resumen_por_modo(ejecuciones, "con_controles")
        self.assertEqual(resumen["ejecuciones"], 1)
        self.assertEqual(resumen["ejecuciones_fallidas"], 1)
        self.assertEqual(resumen["duracion_promedio"], 40.0)

    def test_ac33_compara_los_dos_modos(self):
        resumenes = comparar([ejecucion(), ejecucion(modo="sin_controles")])
        self.assertEqual([r["modo"] for r in resumenes], ["con_controles", "sin_controles"])

    def test_ac57_las_peticiones_libres_no_entran_en_la_comparacion(self):
        ejecuciones = [
            ejecucion(),
            ejecucion(especificacion_id="libre-001", veredicto="rechazado", ocultas_fallidas=None, llamadas=9),
            ejecucion(especificacion_id="libre-002", estado="error", veredicto=None),
        ]
        resumen = resumen_por_modo(ejecuciones, "con_controles")
        self.assertEqual((resumen["ejecuciones"], resumen["ejecuciones_fallidas"]), (1, 0))
        self.assertEqual(resumen["llamadas_promedio"], 3.0)

    def test_ac33_sin_ejecuciones(self):
        resumen = resumen_por_modo([], "con_controles")
        self.assertEqual(resumen["ejecuciones"], 0)
        self.assertIsNone(resumen["revision_humana_porcentaje"])
        self.assertIsNone(resumen["duracion_promedio"])


if __name__ == "__main__":
    unittest.main()

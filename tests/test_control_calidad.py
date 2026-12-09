"""Pruebas del control de calidad (acceptance-criteria.md AC01 a AC12)."""
import unittest

from nucleo.control_calidad import (
    ACEPTADO,
    NO_APLICA,
    NO_CUMPLE,
    RECHAZADO,
    REVISION_HUMANA,
    criterios_sin_prueba,
    evaluar,
    rechazo_seguro,
)

ESPECIFICACION = {"criterios": [{"id": "AC01", "descripcion": "a"}, {"id": "AC02", "descripcion": "b"}]}

PRUEBAS = """
import unittest

class TestModulo(unittest.TestCase):
    def test_ac01_caso(self):
        pass

    def test_ac02_caso(self):
        pass
"""

REVISION_CUMPLE = {"veredicto_revisor": "cumple"}


def mediciones(**cambios):
    """Mediciones que aprueban todo; cada prueba cambia solo lo que necesita."""
    base = {"error": None, "pruebas_total": 10, "pruebas_fallidas": 0, "cobertura": 95.0, "mutacion": 80.0}
    base.update(cambios)
    return base


def evaluar_con(pruebas=PRUEBAS, revision=REVISION_CUMPLE, **cambios):
    return evaluar(ESPECIFICACION, pruebas, mediciones(**cambios), revision)


def resultado_de(evaluacion, regla):
    return next(r["resultado"] for r in evaluacion["reglas"] if r["regla"] == regla)


def detalle_de(evaluacion, regla):
    return next(r["detalle"] for r in evaluacion["reglas"] if r["regla"] == regla)


class TestRechazo(unittest.TestCase):
    def test_ac01_codigo_que_no_carga(self):
        evaluacion = evaluar_con(error="carga", pruebas_total=None, pruebas_fallidas=None,
                                 cobertura=None, mutacion=None)
        self.assertEqual(evaluacion["veredicto"], RECHAZADO)
        self.assertEqual(resultado_de(evaluacion, "RN-05.1"), NO_CUMPLE)

    def test_ac02_tiempo_excedido(self):
        evaluacion = evaluar_con(error="tiempo", pruebas_total=None, pruebas_fallidas=None,
                                 cobertura=None, mutacion=None)
        self.assertEqual(evaluacion["veredicto"], RECHAZADO)
        self.assertEqual(resultado_de(evaluacion, "RN-05.2"), NO_CUMPLE)

    def test_ac03_sin_pruebas(self):
        self.assertEqual(evaluar_con(pruebas_total=0)["veredicto"], RECHAZADO)

    def test_ac03_prueba_fallida(self):
        self.assertEqual(evaluar_con(pruebas_fallidas=1)["veredicto"], RECHAZADO)


class TestUmbrales(unittest.TestCase):
    def test_ac04_limites_de_cobertura(self):
        casos = [(69.9, RECHAZADO), (70.0, REVISION_HUMANA), (84.9, REVISION_HUMANA), (85.0, ACEPTADO)]
        for cobertura, esperado in casos:
            with self.subTest(cobertura=cobertura):
                self.assertEqual(evaluar_con(cobertura=cobertura)["veredicto"], esperado)

    def test_ac05_limites_de_mutacion(self):
        casos = [(49.9, RECHAZADO), (50.0, REVISION_HUMANA), (69.9, REVISION_HUMANA), (70.0, ACEPTADO)]
        for mutacion, esperado in casos:
            with self.subTest(mutacion=mutacion):
                self.assertEqual(evaluar_con(mutacion=mutacion)["veredicto"], esperado)


class TestRevisionHumana(unittest.TestCase):
    def test_ac06_criterio_sin_prueba(self):
        pruebas = PRUEBAS.replace("test_ac02_caso", "test_otro_caso")
        evaluacion = evaluar_con(pruebas=pruebas)
        self.assertEqual(evaluacion["veredicto"], REVISION_HUMANA)
        self.assertEqual(resultado_de(evaluacion, "RN-05.8"), NO_CUMPLE)

    def test_ac06_ac01_no_cubre_ac010(self):
        criterios = [{"id": "AC01"}, {"id": "AC010"}]
        self.assertEqual(criterios_sin_prueba(criterios, "def test_ac01_x(): pass"), ["AC010"])
        self.assertEqual(criterios_sin_prueba(criterios, "def test_ac010_x(): pass"), ["AC01"])

    def test_ac06_pruebas_con_error_de_sintaxis_no_cubren_nada(self):
        self.assertEqual(criterios_sin_prueba(ESPECIFICACION["criterios"], "def test_ac01_x(:"), ["AC01", "AC02"])

    def test_ac07_revisor_en_desacuerdo(self):
        for opinion in ("no_cumple", "dudoso"):
            with self.subTest(opinion=opinion):
                evaluacion = evaluar_con(revision={"veredicto_revisor": opinion})
                self.assertEqual(evaluacion["veredicto"], REVISION_HUMANA)

    def test_ac08_revisor_sin_respuesta_valida(self):
        evaluacion = evaluar_con(revision=None)
        self.assertEqual(evaluacion["veredicto"], REVISION_HUMANA)
        self.assertEqual(resultado_de(evaluacion, "RN-05.10"), NO_CUMPLE)

    def test_ac09_mutacion_nula(self):
        evaluacion = evaluar_con(mutacion=None)
        self.assertEqual(evaluacion["veredicto"], REVISION_HUMANA)
        self.assertEqual(resultado_de(evaluacion, "RN-05.11"), NO_CUMPLE)
        self.assertEqual(resultado_de(evaluacion, "RN-05.5"), NO_APLICA)
        self.assertEqual(resultado_de(evaluacion, "RN-05.7"), NO_APLICA)

    def test_ac09_mutacion_nula_no_salva_de_un_rechazo(self):
        self.assertEqual(evaluar_con(mutacion=None, cobertura=50.0)["veredicto"], RECHAZADO)


class TestRechazoSeguro(unittest.TestCase):
    def test_ac35_detecta_cada_condicion_de_rechazo(self):
        casos = {
            "carga": {"error": "carga"},
            "tiempo": {"error": "tiempo"},
            "sin pruebas": {"pruebas_total": 0},
            "pruebas fallidas": {"pruebas_fallidas": 1},
            "cobertura baja": {"cobertura": 69.9},
            "mutación baja": {"mutacion": 49.9},
        }
        for nombre, cambios in casos.items():
            with self.subTest(caso=nombre):
                self.assertTrue(rechazo_seguro(mediciones(**cambios)))

    def test_ac35_sin_rechazo_aunque_haya_zona_gris_o_falte_la_mutacion(self):
        for cambios in ({}, {"cobertura": 75.0}, {"mutacion": 60.0}, {"mutacion": None}):
            with self.subTest(cambios=cambios):
                self.assertFalse(rechazo_seguro(mediciones(**cambios)))

    def test_ac35_revisor_no_consultado_no_da_un_motivo_falso(self):
        evaluacion = evaluar_con(mutacion=40.0, revision=None)
        self.assertEqual(evaluacion["veredicto"], RECHAZADO)
        self.assertEqual(resultado_de(evaluacion, "RN-05.9"), NO_APLICA)
        self.assertEqual(resultado_de(evaluacion, "RN-05.10"), NO_APLICA)

    def test_ac35_mutacion_no_medida_por_rechazo_no_da_un_motivo_falso(self):
        evaluacion = evaluar_con(pruebas_fallidas=1, mutacion=None, revision=None)
        self.assertEqual(evaluacion["veredicto"], RECHAZADO)
        self.assertEqual(resultado_de(evaluacion, "RN-05.11"), NO_APLICA)
        self.assertIn("ya hay rechazo", detalle_de(evaluacion, "RN-05.5"))


class TestVeredicto(unittest.TestCase):
    def test_ac10_todo_aprobado(self):
        self.assertEqual(evaluar_con()["veredicto"], ACEPTADO)

    def test_ac11_el_rechazo_gana_a_la_revision_humana(self):
        evaluacion = evaluar_con(pruebas_fallidas=2, cobertura=75.0, revision=None)
        self.assertEqual(evaluacion["veredicto"], RECHAZADO)

    def test_ac12_lista_las_once_reglas(self):
        evaluacion = evaluar_con()
        self.assertEqual([r["regla"] for r in evaluacion["reglas"]], [f"RN-05.{n}" for n in range(1, 12)])
        for regla in evaluacion["reglas"]:
            with self.subTest(regla=regla["regla"]):
                self.assertIn(regla["resultado"], ("cumple", "no_cumple", "no_aplica"))
                self.assertTrue(regla["detalle"])


if __name__ == "__main__":
    unittest.main()

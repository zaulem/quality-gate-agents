"""Pruebas del ejecutor (acceptance-criteria.md AC19 a AC21).

Usan código escrito a mano, sin IA, y una carpeta temporal fuera del repositorio.
"""
import tempfile
import unittest
from pathlib import Path

from nucleo.ejecutor import RAIZ_REPO, crear_carpeta, ejecutar

CODIGO = """
def doble(x):
    if x < 0:
        return 0
    return x * 2
"""

PRUEBAS_COMPLETAS = """
import unittest
from calc import doble

class TestDoble(unittest.TestCase):
    def test_positivo(self):
        self.assertEqual(doble(3), 6)

    def test_negativo(self):
        self.assertEqual(doble(-1), 0)
"""

PRUEBAS_PARCIALES = """
import unittest
from calc import doble

class TestDoble(unittest.TestCase):
    def test_positivo(self):
        self.assertEqual(doble(3), 6)
"""


class TestEjecutor(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.base = self._temporal.name

    def tearDown(self):
        self._temporal.cleanup()

    def ejecutar(self, codigo, pruebas, **opciones):
        return ejecutar(codigo, pruebas, "calc.py", carpeta_base=self.base, **opciones)

    def test_ac19_pruebas_que_pasan_y_cobertura_completa(self):
        mediciones = self.ejecutar(CODIGO, PRUEBAS_COMPLETAS)
        self.assertIsNone(mediciones["error"])
        self.assertEqual(mediciones["pruebas_total"], 2)
        self.assertEqual(mediciones["pruebas_fallidas"], 0)
        self.assertEqual(mediciones["cobertura"], 100.0)

    def test_ac19_cobertura_parcial(self):
        mediciones = self.ejecutar(CODIGO, PRUEBAS_PARCIALES)
        self.assertEqual(mediciones["cobertura"], 75.0)  # 3 de 4 líneas

    def test_ac19_prueba_que_falla(self):
        pruebas = PRUEBAS_COMPLETAS.replace("doble(3), 6", "doble(3), 7")
        mediciones = self.ejecutar(CODIGO, pruebas)
        self.assertEqual(mediciones["pruebas_total"], 2)
        self.assertEqual(mediciones["pruebas_fallidas"], 1)
        self.assertIn("test_positivo", mediciones["salida"])

    def test_ac19_varios_subtest_fallidos_cuentan_como_una_prueba(self):
        pruebas = PRUEBAS_COMPLETAS + """
class TestCasos(unittest.TestCase):
    def test_varios(self):
        for valor in (1, 2, 3):
            with self.subTest(valor=valor):
                self.assertEqual(doble(valor), 0)
"""
        mediciones = self.ejecutar(CODIGO, pruebas)
        self.assertEqual(mediciones["pruebas_total"], 3)
        self.assertEqual(mediciones["pruebas_fallidas"], 1)

    def test_ac19_sin_cobertura_cuenta_igual_las_pruebas(self):
        pruebas = PRUEBAS_COMPLETAS.replace("doble(3), 6", "doble(3), 7")
        mediciones = self.ejecutar(CODIGO, pruebas, con_cobertura=False)
        self.assertEqual(mediciones["pruebas_total"], 2)
        self.assertEqual(mediciones["pruebas_fallidas"], 1)
        self.assertIsNone(mediciones["cobertura"])

    def test_ac19_lo_que_imprime_el_codigo_no_altera_la_medicion(self):
        codigo = 'print(\'{"error": "carga"}\')\n' + CODIGO
        mediciones = self.ejecutar(codigo, PRUEBAS_COMPLETAS)
        self.assertIsNone(mediciones["error"])
        self.assertEqual(mediciones["pruebas_fallidas"], 0)

    def test_ac20_tiempo_limite(self):
        codigo = CODIGO + "\ndef nunca_termina():\n    while True:\n        pass\n"
        pruebas = PRUEBAS_COMPLETAS + """
class TestLento(unittest.TestCase):
    def test_lento(self):
        from calc import nunca_termina
        nunca_termina()
"""
        mediciones = self.ejecutar(codigo, pruebas, tiempo_limite=3)
        self.assertEqual(mediciones["error"], "tiempo")
        self.assertIsNone(mediciones["pruebas_total"])

    def test_ac21_error_de_sintaxis_en_el_codigo(self):
        mediciones = self.ejecutar("def doble(x)\n    return x\n", PRUEBAS_COMPLETAS)
        self.assertEqual(mediciones["error"], "carga")
        self.assertIn("SyntaxError", mediciones["salida"])

    def test_ac21_error_de_importacion_en_las_pruebas(self):
        pruebas = PRUEBAS_COMPLETAS.replace("from calc import doble", "from calc import triple")
        mediciones = self.ejecutar(CODIGO, pruebas)
        self.assertEqual(mediciones["error"], "carga")

    def test_borra_la_subcarpeta_al_terminar(self):
        self.ejecutar(CODIGO, PRUEBAS_COMPLETAS)
        self.assertEqual(list(Path(self.base).iterdir()), [])

    def test_se_niega_a_usar_una_carpeta_dentro_del_repositorio(self):
        with self.assertRaises(ValueError):
            crear_carpeta(RAIZ_REPO / "sandbox")


if __name__ == "__main__":
    unittest.main()

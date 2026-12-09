"""Pruebas del mutador (acceptance-criteria.md AC22 a AC24)."""
import tempfile
import unittest

from nucleo.mutador import generar_mutantes, medir_mutacion

CODIGO_ES_MAYOR = """
def es_mayor(x):
    return x > 10
"""

PRUEBAS_DEBILES = """
import unittest
from calc import es_mayor

class TestEsMayor(unittest.TestCase):
    def test_mayor(self):
        self.assertTrue(es_mayor(11))

    def test_menor(self):
        self.assertFalse(es_mayor(5))
"""

PRUEBAS_CON_LIMITE = PRUEBAS_DEBILES + """
class TestLimite(unittest.TestCase):
    def test_limite(self):
        self.assertFalse(es_mayor(10))
"""


class TestGenerarMutantes(unittest.TestCase):
    def test_ac22_cada_operador_de_la_tabla(self):
        casos = [
            ("a < b", "a <= b"), ("a <= b", "a < b"),
            ("a > b", "a >= b"), ("a >= b", "a > b"),
            ("a == b", "a != b"), ("a != b", "a == b"),
            ("a + b", "a - b"), ("a - b", "a + b"),
            ("True", "False"), ("False", "True"),
            ("a and b", "a or b"), ("a or b", "a and b"),
        ]
        for original, esperado in casos:
            with self.subTest(original=original):
                mutantes = generar_mutantes(f"x = {original}")
                self.assertEqual(len(mutantes), 1)
                self.assertEqual(mutantes[0]["codigo"], f"x = {esperado}")

    def test_ac22_un_mutante_por_operador_y_uno_a_la_vez(self):
        codigo = "def f(a, b):\n    if a < b and a != 0:\n        return a + b\n    return True\n"
        mutantes = generar_mutantes(codigo)
        self.assertEqual(len(mutantes), 5)  # <, !=, and, +, True
        self.assertEqual(len({m["codigo"] for m in mutantes}), 5)
        self.assertIn("línea 2: < → <=", [m["descripcion"] for m in mutantes])

    def test_ac22_comparacion_encadenada(self):
        self.assertEqual(len(generar_mutantes("x = a < b <= c")), 2)

    def test_ac22_operadores_fuera_de_la_tabla(self):
        self.assertEqual(generar_mutantes("x += 1\ny = -x\nz = a * b\n"), [])

    def test_ac22_siempre_los_mismos_mutantes(self):
        codigo = "def f(a, b):\n    return a < b or a == b + 1\n"
        self.assertEqual(generar_mutantes(codigo), generar_mutantes(codigo))

    def test_ac22_codigo_con_error_de_sintaxis(self):
        self.assertEqual(generar_mutantes("def f(:\n"), [])


class TestMedirMutacion(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.base = self._temporal.name

    def tearDown(self):
        self._temporal.cleanup()

    def medir(self, codigo, pruebas, **opciones):
        return medir_mutacion(codigo, pruebas, "calc.py", carpeta_base=self.base, **opciones)

    def test_ac23_pruebas_debiles_no_detectan_el_limite(self):
        resultado = self.medir(CODIGO_ES_MAYOR, PRUEBAS_DEBILES)
        self.assertEqual(resultado["mutantes_total"], 1)
        self.assertEqual(resultado["mutacion"], 0.0)
        self.assertEqual(resultado["sobrevivientes"], ["línea 3: > → >="])

    def test_ac23_pruebas_que_revisan_el_limite(self):
        resultado = self.medir(CODIGO_ES_MAYOR, PRUEBAS_CON_LIMITE)
        self.assertEqual(resultado["mutacion"], 100.0)
        self.assertEqual(resultado["sobrevivientes"], [])

    def test_ac23_tiempo_agotado_cuenta_como_detectado(self):
        codigo = "def contar(n):\n    i = 0\n    while i < n:\n        i = i + 1\n    return i\n"
        pruebas = (
            "import unittest\nfrom calc import contar\n\n"
            "class TestContar(unittest.TestCase):\n"
            "    def test_contar(self):\n        self.assertEqual(contar(3), 3)\n"
        )
        # "<" -> "<=" devuelve 4 (prueba falla); "+" -> "-" no termina (tiempo agotado)
        resultado = self.medir(codigo, pruebas, tiempo_limite=2)
        self.assertEqual(resultado["mutantes_total"], 2)
        self.assertEqual(resultado["mutantes_detectados"], 2)

    def test_ac24_sin_operadores_la_mutacion_es_nula(self):
        resultado = self.medir("def doble(x):\n    return x * 2\n", PRUEBAS_DEBILES)
        self.assertEqual(resultado["mutantes_total"], 0)
        self.assertIsNone(resultado["mutacion"])

    def test_avisa_el_progreso_por_mutante(self):
        avisos = []
        self.medir("def f(a, b):\n    return a < b or a == b\n", PRUEBAS_DEBILES, al_avanzar=avisos.append)
        self.assertEqual(avisos, [
            "Pruebas de mutación: 1 de 3",
            "Pruebas de mutación: 2 de 3",
            "Pruebas de mutación: 3 de 3",
        ])


if __name__ == "__main__":
    unittest.main()

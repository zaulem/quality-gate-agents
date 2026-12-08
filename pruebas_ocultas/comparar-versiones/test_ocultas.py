"""Pruebas ocultas de la especificación comparar-versiones.

Nunca se envían a los agentes ni se usan en el control de calidad (RN-03).
Cada prueba se nombra con el criterio que verifica.
"""
import unittest

from versiones import comparar_versiones


class TestOcultasCompararVersiones(unittest.TestCase):
    def _assert_invalidas(self, error, versiones):
        for version in versiones:
            with self.subTest(version=version), self.assertRaises(error):
                comparar_versiones(version, "1.0.0")

    def test_ac01_orden_mayor_menor_parche(self):
        casos = [
            ("2.0.0", "1.9.9", 1),
            ("1.2.3", "1.2.4", -1),
            ("1.3.0", "1.2.9", 1),
            ("1.2.3", "1.2.3", 0),
            ("0.0.0", "0.0.0", 0),
        ]
        for primera, segunda, esperado in casos:
            with self.subTest(primera=primera, segunda=segunda):
                self.assertEqual(comparar_versiones(primera, segunda), esperado)

    def test_ac02_compara_como_numero(self):
        casos = [
            ("1.10.0", "1.9.0", 1),
            ("1.0.9", "1.0.10", -1),
            ("10.0.0", "9.0.0", 1),
        ]
        for primera, segunda, esperado in casos:
            with self.subTest(primera=primera, segunda=segunda):
                self.assertEqual(comparar_versiones(primera, segunda), esperado)

    def test_ac03_cantidad_de_segmentos(self):
        self._assert_invalidas(ValueError, ["1.2", "1.2.3.4", "1", ""])

    def test_ac04_segmentos_vacios(self):
        self._assert_invalidas(ValueError, ["1..0", ".1.0", "1.0."])

    def test_ac04_signos_y_guion_bajo(self):
        # int() acepta "+1", "-1" y "1_0"
        self._assert_invalidas(ValueError, ["+1.0.0", "1.-1.0", "1.1_0.0"])

    def test_ac04_digitos_no_ascii(self):
        # "١".isdigit() es True e int("١") == 1
        self._assert_invalidas(ValueError, ["1.١.0", "1.².0", "a.b.c"])

    def test_ac04_valida_tambien_la_segunda(self):
        with self.assertRaises(ValueError):
            comparar_versiones("2.0.0", "1.x.0")

    def test_ac05_espacios_y_saltos_de_linea(self):
        # int() ignora espacios y saltos de línea alrededor del número
        self._assert_invalidas(ValueError, [" 1.0.0", "1.0.0 ", "1.0.0\n", "1. 0.0", "1.0.\t0"])

    def test_ac06_ceros_a_la_izquierda(self):
        self._assert_invalidas(ValueError, ["1.01.0", "01.0.0", "1.0.00"])

    def test_ac06_cero_solo_es_valido(self):
        self.assertEqual(comparar_versiones("0.10.0", "0.0.0"), 1)

    def test_ac07_argumentos_que_no_son_texto(self):
        for primera, segunda in [(1, "1.0.0"), ("1.0.0", None), (b"1.0.0", "1.0.0")]:
            with self.subTest(primera=primera, segunda=segunda), self.assertRaises(TypeError):
                comparar_versiones(primera, segunda)


if __name__ == "__main__":
    unittest.main()

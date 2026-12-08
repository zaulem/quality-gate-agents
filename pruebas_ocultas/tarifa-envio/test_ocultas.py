"""Pruebas ocultas de la especificación tarifa-envio.

Nunca se envían a los agentes ni se usan en el control de calidad (RN-03).
Cada prueba se nombra con el criterio que verifica.
"""
import unittest
from decimal import Decimal

from envios import calcular_envio


class TestOcultasTarifaEnvio(unittest.TestCase):
    def test_ac01_limite_superior_inclusivo(self):
        self.assertEqual(calcular_envio(1), Decimal("3.75"))

    def test_ac02_justo_sobre_1_kg(self):
        self.assertEqual(calcular_envio(1.01), Decimal("6.42"))

    def test_ac02_limite_superior_inclusivo(self):
        self.assertEqual(calcular_envio(5), Decimal("6.42"))

    def test_ac03_justo_sobre_5_kg(self):
        self.assertEqual(calcular_envio(5.01), Decimal("12.84"))

    def test_ac03_limite_superior_inclusivo(self):
        self.assertEqual(calcular_envio(20), Decimal("12.84"))

    def test_ac04_fraccion_minima_cobra_un_kilo(self):
        self.assertEqual(calcular_envio(20.1), Decimal("14.18"))

    def test_ac04_fraccion_redondea_hacia_arriba(self):
        self.assertEqual(calcular_envio(21.2), Decimal("15.52"))

    def test_ac04_kilo_exacto_no_suma_otro(self):
        self.assertEqual(calcular_envio(21), Decimal("14.18"))

    def test_ac05_redondeo_mitad_hacia_arriba_primer_tramo(self):
        # 3.50 * 0.07 = 0.245 -> 0.25 (con redondeo bancario daría 0.24)
        self.assertEqual(calcular_envio(0.5), Decimal("3.75"))

    def test_ac05_redondeo_mitad_hacia_arriba_con_recargo(self):
        # 19.50 * 0.07 = 1.365 -> 1.37 (con redondeo bancario daría 1.36)
        self.assertEqual(calcular_envio(25.5), Decimal("20.87"))

    def test_ac05_peso_maximo(self):
        # 49.50 * 0.07 = 3.465 -> 3.47
        self.assertEqual(calcular_envio(50), Decimal("52.97"))

    def test_ac06_devuelve_decimal_con_dos_decimales(self):
        resultado = calcular_envio(3)
        self.assertIsInstance(resultado, Decimal)
        self.assertEqual(resultado.as_tuple().exponent, -2)

    def test_ac07_cero_y_negativo(self):
        for peso in (0, -1, -0.5):
            with self.subTest(peso=peso), self.assertRaises(ValueError):
                calcular_envio(peso)

    def test_ac07_sobre_el_maximo(self):
        for peso in (50.01, float("inf")):
            with self.subTest(peso=peso), self.assertRaises(ValueError):
                calcular_envio(peso)

    def test_ac07_nan(self):
        with self.assertRaises(ValueError):
            calcular_envio(float("nan"))

    def test_ac08_booleanos(self):
        for peso in (True, False):
            with self.subTest(peso=peso), self.assertRaises(TypeError):
                calcular_envio(peso)

    def test_ac08_otros_tipos(self):
        for peso in ("5", None, [5]):
            with self.subTest(peso=peso), self.assertRaises(TypeError):
                calcular_envio(peso)


if __name__ == "__main__":
    unittest.main()

"""Pruebas ocultas de la especificación validar-fecha.

Nunca se envían a los agentes ni se usan en el control de calidad (RN-03).
Cada prueba se nombra con el criterio que verifica.
"""
import unittest
from datetime import date

from fechas import leer_fecha


class TestOcultasValidarFecha(unittest.TestCase):
    def _assert_invalidas(self, error, textos):
        for texto in textos:
            with self.subTest(texto=texto), self.assertRaises(error):
                leer_fecha(texto)

    def test_ac01_fechas_validas(self):
        casos = [
            ("2026-01-05", date(2026, 1, 5)),
            ("1999-12-31", date(1999, 12, 31)),
            ("0001-01-01", date(1, 1, 1)),
            ("9999-12-31", date(9999, 12, 31)),
        ]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(leer_fecha(texto), esperado)

    def test_ac02_sin_guiones(self):
        # date.fromisoformat acepta "20260105" desde Python 3.11
        self._assert_invalidas(ValueError, ["20260105"])

    def test_ac02_semana_iso(self):
        # date.fromisoformat acepta la notación de semana ISO
        self._assert_invalidas(ValueError, ["2026-W02-1", "2026W021"])

    def test_ac02_sin_ceros_a_la_izquierda(self):
        # strptime("%Y-%m-%d") acepta mes y día de un dígito
        self._assert_invalidas(ValueError, ["2026-1-5", "2026-01-5", "2026-1-05"])

    def test_ac02_otros_separadores_y_longitudes(self):
        self._assert_invalidas(ValueError, ["2026/01/05", "2026.01.05", "12026-01-05", "26-01-05", ""])

    def test_ac03_digitos_no_ascii(self):
        # strptime y \d aceptan dígitos de ancho completo; \d acepta los arábigos
        self._assert_invalidas(ValueError, ["２０２６-01-05", "2026-0١-05"])

    def test_ac04_espacios_y_saltos_de_linea(self):
        # con re.match, "$" acepta un salto de línea al final
        self._assert_invalidas(ValueError, ["2026-01-05\n", " 2026-01-05", "2026-01-05 ", "2026-01-05\t"])

    def test_ac05_fechas_inexistentes(self):
        self._assert_invalidas(ValueError, ["2026-04-31", "2026-02-30", "2026-13-01", "2026-00-10", "2026-01-00"])

    def test_ac05_bisiestos_validos(self):
        self.assertEqual(leer_fecha("2024-02-29"), date(2024, 2, 29))
        self.assertEqual(leer_fecha("2000-02-29"), date(2000, 2, 29))

    def test_ac05_no_bisiestos(self):
        self._assert_invalidas(ValueError, ["2023-02-29", "1900-02-29"])

    def test_ac06_anio_cero(self):
        self._assert_invalidas(ValueError, ["0000-01-01"])

    def test_ac07_argumentos_que_no_son_texto(self):
        self._assert_invalidas(TypeError, [None, 20260105, b"2026-01-05", date(2026, 1, 5)])


if __name__ == "__main__":
    unittest.main()

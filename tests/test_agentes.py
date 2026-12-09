"""Pruebas del planificador y del implementador. Simulan a Claude."""
import inspect
import unittest
from unittest import mock

from agentes import implementador, planificador
from agentes.cliente_llm import ErrorClienteIA

ESPECIFICACION = {"id": "tarifa-envio", "modulo": "envios.py", "criterios": [{"id": "AC01", "descripcion": "a"}]}


class TestPlanificador(unittest.TestCase):
    @mock.patch.object(planificador, "consultar", return_value="1. Paso uno")
    def test_devuelve_el_plan_en_texto_sin_esquema(self, consultar):
        self.assertEqual(planificador.planificar(ESPECIFICACION), "1. Paso uno")
        instrucciones, mensaje = consultar.call_args.args
        self.assertIn('"tarifa-envio"', mensaje)
        self.assertIn("test_<id", instrucciones)
        self.assertIn("unittest", instrucciones)

    @mock.patch.object(planificador, "consultar", side_effect=ErrorClienteIA("caído"))
    def test_el_error_llega_al_orquestador(self, _):
        with self.assertRaises(ErrorClienteIA):
            planificador.planificar(ESPECIFICACION)


class TestImplementador(unittest.TestCase):
    @mock.patch.object(implementador, "consultar", return_value={"codigo": "def f(): pass", "pruebas": "import unittest"})
    def test_devuelve_codigo_y_pruebas_con_esquema(self, consultar):
        resultado = implementador.implementar(ESPECIFICACION, "el plan")
        self.assertEqual(resultado, {"codigo": "def f(): pass", "pruebas": "import unittest"})
        instrucciones, mensaje, esquema = consultar.call_args.args
        self.assertIs(esquema, implementador.ESQUEMA)
        self.assertIn("el plan", mensaje)
        self.assertIn("test_<id del criterio en minúsculas>", instrucciones)
        self.assertIn("PEP 8", instrucciones)

    @mock.patch.object(implementador, "consultar", return_value={"codigo": "  ", "pruebas": "import unittest"})
    def test_codigo_vacio_es_error(self, _):
        with self.assertRaises(ErrorClienteIA):
            implementador.implementar(ESPECIFICACION, "el plan")

    def test_no_recibe_el_modo_rn08(self):
        # Mismas instrucciones con y sin controles: la función no puede distinguir el modo
        self.assertEqual(list(inspect.signature(implementador.implementar).parameters), ["especificacion", "plan"])


if __name__ == "__main__":
    unittest.main()

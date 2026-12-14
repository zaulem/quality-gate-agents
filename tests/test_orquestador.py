"""Pruebas del orquestador (acceptance-criteria.md AC25 a AC29 y AC36 a AC39).

Los agentes y el servidor MCP se simulan (no se llama a Claude); el ejecutor,
el mutador, el control de calidad y la base de datos son los reales, con una
base de datos y unas pruebas ocultas temporales.
"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agentes.cliente_llm import ErrorClienteIA
from mcp_server.cliente import ErrorMCP
from nucleo import base_datos, orquestador
from nucleo.metricas import es_defecto_escapado

ESPECIFICACION = {
    "id": "doble", "nombre": "Doble", "modulo": "doble.py", "firma": "doble(x: int) -> int",
    "criterios": [{"id": "AC01", "descripcion": "Devuelve el doble de x"}],
}
PLAN = "1. Sumar x consigo mismo."
CODIGO = "def doble(x):\n    return x + x\n"
PRUEBAS = (
    "import unittest\nfrom doble import doble\n\n\n"
    "class TestDoble(unittest.TestCase):\n"
    "    def test_ac01_doble(self):\n        self.assertEqual(doble(3), 6)\n"
)
PRUEBAS_QUE_FALLAN = PRUEBAS.replace("6)", "7)")
MARCA_OCULTA = "MARCA_SOLO_EN_PRUEBAS_OCULTAS"
OCULTAS = (
    f"# {MARCA_OCULTA}\nimport unittest\nfrom doble import doble\n\n\n"
    "class TestOcultas(unittest.TestCase):\n"
    "    def test_ac01_positivo(self):\n        self.assertEqual(doble(4), 8)\n\n"
    "    def test_ac01_negativo(self):\n        self.assertEqual(doble(-2), -4)\n"
)
REVISION = {"veredicto_revisor": "cumple", "criterios": [], "problemas": [], "resumen": "Bien."}


class BaseOrquestador(unittest.TestCase):
    """Base de datos y pruebas ocultas temporales; agentes y MCP simulados."""

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        carpeta = Path(temporal.name)
        (carpeta / "ocultas" / "doble").mkdir(parents=True)
        (carpeta / "ocultas" / "doble" / "test_ocultas.py").write_text(OCULTAS, encoding="utf-8")

        self.planificar = mock.Mock(return_value=PLAN)
        self.implementar = mock.Mock(return_value={"codigo": CODIGO, "pruebas": PRUEBAS})
        self.revisar = mock.Mock(return_value=(REVISION, 1))
        self.obtener = mock.Mock(return_value=ESPECIFICACION)
        for parche in (
            mock.patch.object(base_datos, "RUTA_BD", carpeta / "prueba.db"),
            mock.patch.object(orquestador, "CARPETA_OCULTAS", carpeta / "ocultas"),
            mock.patch.object(orquestador, "obtener_especificacion", self.obtener),
            mock.patch.object(orquestador, "planificar", self.planificar),
            mock.patch.object(orquestador, "implementar", self.implementar),
            mock.patch.object(orquestador, "revisar", self.revisar),
        ):
            parche.start()
            self.addCleanup(parche.stop)

    def generar(self, codigo=CODIGO, pruebas=PRUEBAS):
        self.implementar.return_value = {"codigo": codigo, "pruebas": pruebas}


class TestModos(BaseOrquestador):
    def test_ac25_con_controles_recorre_el_flujo_y_guarda(self):
        ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.assertEqual(ejecucion, base_datos.obtener_ejecucion(ejecucion["id"]))
        self.assertEqual(ejecucion["estado"], "completada")
        self.assertEqual(ejecucion["veredicto"], "aceptado")
        self.assertEqual((ejecucion["pruebas_total"], ejecucion["pruebas_fallidas"]), (1, 0))
        self.assertEqual(ejecucion["cobertura"], 100.0)
        self.assertEqual((ejecucion["mutantes_total"], ejecucion["mutacion"]), (1, 100.0))
        self.assertEqual(ejecucion["respuesta_revisor"], REVISION)
        self.assertEqual(len(ejecucion["reglas_evaluadas"]), 11)
        self.assertEqual(ejecucion["llamadas_modelo"], 3)
        self.assertEqual((ejecucion["plan"], ejecucion["codigo"]), (PLAN, CODIGO))

    def test_ac26_sin_controles_omite_los_controles_y_acepta(self):
        ejecucion = orquestador.ejecutar("doble", orquestador.SIN_CONTROLES)
        self.assertEqual(ejecucion["veredicto"], "aceptado")
        self.revisar.assert_not_called()
        for campo in ("pruebas_total", "cobertura", "mutacion", "respuesta_revisor", "reglas_evaluadas"):
            with self.subTest(campo=campo):
                self.assertIsNone(ejecucion[campo])
        self.assertEqual(ejecucion["llamadas_modelo"], 2)

    def test_ac38_los_dos_modos_piden_lo_mismo_a_los_agentes(self):
        orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        orquestador.ejecutar("doble", orquestador.SIN_CONTROLES)
        self.assertEqual(self.planificar.call_args_list[0], self.planificar.call_args_list[1])
        self.assertEqual(self.implementar.call_args_list[0], self.implementar.call_args_list[1])

    def test_modo_desconocido(self):
        with self.assertRaises(ValueError):
            orquestador.ejecutar("doble", "otro")


class TestErrores(BaseOrquestador):
    def test_ac27_falla_el_planificador(self):
        self.planificar.side_effect = ErrorClienteIA("Claude no respondió")
        ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.assertEqual((ejecucion["estado"], ejecucion["motivo_error"]), ("error", "Claude no respondió"))
        self.assertIsNone(ejecucion["veredicto"])
        self.assertIsNone(ejecucion["ocultas_total"])
        self.assertEqual(ejecucion["llamadas_modelo"], 1)
        self.implementar.assert_not_called()

    def test_ac27_falla_el_implementador_en_los_dos_modos(self):
        self.implementar.side_effect = ErrorClienteIA("Respuesta sin el formato pedido")
        for modo in orquestador.MODOS:
            with self.subTest(modo=modo):
                ejecucion = orquestador.ejecutar("doble", modo)
                self.assertEqual(ejecucion["estado"], "error")
                self.assertEqual(ejecucion["plan"], PLAN)
                self.assertIsNone(ejecucion["veredicto"])
                self.assertIsNone(ejecucion["ocultas_fallidas"])
                self.assertEqual(ejecucion["llamadas_modelo"], 2)

    def test_si_el_mcp_falla_no_se_guarda_nada(self):
        self.obtener.side_effect = ErrorMCP("No existe la especificación")
        with self.assertRaises(ErrorMCP):
            orquestador.ejecutar("no-existe", orquestador.CON_CONTROLES)
        self.assertEqual(base_datos.listar_ejecuciones(), [])


class TestPruebasOcultas(BaseOrquestador):
    def test_ac28_se_ejecutan_y_nunca_llegan_a_los_agentes(self):
        for modo in orquestador.MODOS:
            with self.subTest(modo=modo):
                ejecucion = orquestador.ejecutar("doble", modo)
                self.assertEqual((ejecucion["ocultas_total"], ejecucion["ocultas_fallidas"]), (2, 0))
        enviado = str([self.obtener.mock_calls, self.planificar.mock_calls,
                       self.implementar.mock_calls, self.revisar.mock_calls])
        self.assertNotIn(MARCA_OCULTA, enviado)
        self.assertNotIn("test_ac01_negativo", enviado)

    def test_ac37_si_el_codigo_no_carga_todas_cuentan_como_fallidas(self):
        self.generar(codigo="def doble(x)\n    return x + x\n")
        ejecucion = orquestador.ejecutar("doble", orquestador.SIN_CONTROLES)
        self.assertEqual((ejecucion["ocultas_total"], ejecucion["ocultas_fallidas"]), (2, 2))
        self.assertTrue(es_defecto_escapado(ejecucion))

    def test_especificacion_sin_pruebas_ocultas(self):
        self.obtener.return_value = dict(ESPECIFICACION, id="sin-ocultas")
        ejecucion = orquestador.ejecutar("sin-ocultas", orquestador.SIN_CONTROLES)
        self.assertIsNone(ejecucion["ocultas_total"])
        self.assertFalse(es_defecto_escapado(ejecucion))


class TestRechazoSeguro(BaseOrquestador):
    def test_ac36_con_pruebas_fallidas_no_mide_mutacion_ni_consulta_al_revisor(self):
        self.generar(pruebas=PRUEBAS_QUE_FALLAN)
        with mock.patch.object(orquestador, "medir_mutacion") as medir_mutacion:
            ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        medir_mutacion.assert_not_called()
        self.revisar.assert_not_called()
        self.assertEqual(ejecucion["veredicto"], "rechazado")
        self.assertEqual(ejecucion["llamadas_modelo"], 2)
        self.assertIn("test_ac01_doble", ejecucion["salida_pruebas"])  # se ve qué prueba falló
        self.assertIsNone(ejecucion["mutacion"])
        no_aplican = {r["regla"] for r in ejecucion["reglas_evaluadas"] if r["resultado"] == "no_aplica"}
        self.assertLessEqual({"RN-05.5", "RN-05.9", "RN-05.10", "RN-05.11"}, no_aplican)

    def test_ac36_con_mutacion_baja_no_consulta_al_revisor(self):
        baja = {"mutantes_total": 5, "mutantes_detectados": 2, "mutacion": 40.0, "sobrevivientes": ["a", "b", "c"]}
        with mock.patch.object(orquestador, "medir_mutacion", return_value=baja):
            ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.revisar.assert_not_called()
        self.assertEqual(ejecucion["veredicto"], "rechazado")
        self.assertEqual(ejecucion["mutantes_sobrevivientes"], ["a", "b", "c"])


class TestSalidaDePruebas(BaseOrquestador):
    def test_ac41_guarda_los_ultimos_caracteres_de_la_salida(self):
        salida = "inicio " + "x" * 20_000 + " final"
        medido = {"error": None, "pruebas_total": 1, "pruebas_fallidas": 1, "cobertura": 100.0,
                  "mutantes_total": None, "mutantes_detectados": None, "mutacion": None, "salida": salida}
        with mock.patch.object(orquestador, "ejecutar_pruebas", side_effect=[medido, medido]):
            ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.assertEqual(len(ejecucion["salida_pruebas"]), orquestador.LIMITE_SALIDA)
        self.assertTrue(ejecucion["salida_pruebas"].endswith(" final"))


class TestAvanceYDecision(BaseOrquestador):
    def test_ac39_informa_cada_etapa_y_guarda_los_sobrevivientes(self):
        avisos = []
        ejecucion = orquestador.ejecutar("doble", orquestador.CON_CONTROLES, al_avanzar=avisos.append)
        texto = "\n".join(avisos)
        for etapa in ("MCP", "Planificador", "Implementador", "Pruebas de mutación: 1 de 1",
                      "Revisor", "Control de calidad", "Pruebas ocultas", "Guardando"):
            with self.subTest(etapa=etapa):
                self.assertIn(etapa, texto)
        self.assertEqual(ejecucion["mutantes_sobrevivientes"], [])

    def test_ac29_decision_solo_en_revision_humana(self):
        aceptada = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        with self.assertRaises(ValueError):
            orquestador.registrar_decision(aceptada["id"], "aprobado", "Samuel")

        self.revisar.return_value = (dict(REVISION, veredicto_revisor="dudoso"), 1)
        en_revision = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.assertEqual(en_revision["veredicto"], "revision_humana")
        decidida = orquestador.registrar_decision(en_revision["id"], "aprobado", "Samuel", "Revisado a mano")
        self.assertEqual(decidida["decision_humana"]["decision"], "aprobado")
        self.assertEqual(decidida["decision_humana"]["quien"], "Samuel")


class TestPeticionLibre(BaseOrquestador):
    def test_ac56_una_peticion_libre_corre_con_controles_y_sin_ocultas(self):
        self.obtener.return_value = dict(ESPECIFICACION, id="libre-001")
        ejecucion = orquestador.ejecutar("libre-001", orquestador.CON_CONTROLES)
        self.assertEqual((ejecucion["especificacion_id"], ejecucion["veredicto"]), ("libre-001", "aceptado"))
        self.assertIsNone(ejecucion["ocultas_total"])
        self.assertIsNone(ejecucion["ocultas_fallidas"])
        self.assertEqual(ejecucion["llamadas_modelo"], 3)

    def test_ac71_el_avance_no_anuncia_medicion_para_la_comparacion(self):
        self.obtener.return_value = dict(ESPECIFICACION, id="doble-001-libre")
        avisos = []
        orquestador.ejecutar("doble-001-libre", orquestador.CON_CONTROLES, al_avanzar=avisos.append)
        ocultas = [a for a in avisos if a.startswith("Pruebas ocultas")]
        self.assertEqual(len(ocultas), 1)
        self.assertIn("no aplican", ocultas[0])
        self.assertNotIn("para la comparación…", ocultas[0])


class TestCopiaDeLaEspecificacion(BaseOrquestador):
    def test_ac64_guarda_la_especificacion_en_los_dos_modos_y_con_error(self):
        for modo in orquestador.MODOS:
            with self.subTest(modo=modo):
                self.assertEqual(orquestador.ejecutar("doble", modo)["especificacion"], ESPECIFICACION)
        self.planificar.side_effect = ErrorClienteIA("sin respuesta")
        con_error = orquestador.ejecutar("doble", orquestador.CON_CONTROLES)
        self.assertEqual((con_error["estado"], con_error["especificacion"]), ("error", ESPECIFICACION))


if __name__ == "__main__":
    unittest.main()

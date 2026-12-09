"""Pruebas del cliente de IA (acceptance-criteria.md AC16 a AC18).

No llaman a Claude: simulan la salida de subprocess.run, así que corren en el CI.
"""
import json
import subprocess
import unittest
from unittest import mock

from agentes import cliente_llm
from agentes.cliente_llm import MODELO, ErrorClienteIA, consultar

ESQUEMA = {"type": "object", "properties": {"suma": {"type": "integer"}}, "required": ["suma"]}


def salida(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr=stderr)


def respuesta_json(**campos):
    base = {"is_error": False, "result": "hola"}
    base.update(campos)
    return salida(stdout=json.dumps(base))


class TestClienteLLM(unittest.TestCase):
    def setUp(self):
        parche = mock.patch.object(cliente_llm.subprocess, "run")
        self.run = parche.start()
        self.addCleanup(parche.stop)

    def test_ac16_siempre_con_aislamiento_y_modelo(self):
        self.run.return_value = respuesta_json()
        consultar("Eres el planificador.", "mensaje")
        comando = self.run.call_args.args[0]
        for opcion in ("-p", "--safe-mode", "--no-session-persistence"):
            self.assertIn(opcion, comando)
        self.assertEqual(comando[comando.index("--tools") + 1], "")
        self.assertEqual(comando[comando.index("--output-format") + 1], "json")
        self.assertEqual(comando[comando.index("--model") + 1], MODELO)
        self.assertEqual(comando[comando.index("--system-prompt") + 1], "Eres el planificador.")

    def test_ac16_mensaje_por_stdin_y_sandbox_como_carpeta(self):
        self.run.return_value = respuesta_json()
        consultar("rol", "la especificación")
        opciones = self.run.call_args.kwargs
        self.assertEqual(opciones["input"], "la especificación")
        self.assertEqual(opciones["cwd"], cliente_llm.CARPETA_SANDBOX)
        self.assertEqual(opciones["timeout"], cliente_llm.TIEMPO_LIMITE)
        self.assertNotIn("la especificación", self.run.call_args.args[0])

    def test_ac17_sin_esquema_devuelve_el_texto(self):
        self.run.return_value = respuesta_json(result="el plan")
        self.assertEqual(consultar("rol", "mensaje"), "el plan")
        self.assertNotIn("--json-schema", self.run.call_args.args[0])

    def test_ac17_con_esquema_devuelve_el_objeto_validado(self):
        self.run.return_value = respuesta_json(structured_output={"suma": 5})
        self.assertEqual(consultar("rol", "mensaje", ESQUEMA), {"suma": 5})
        comando = self.run.call_args.args[0]
        self.assertEqual(json.loads(comando[comando.index("--json-schema") + 1]), ESQUEMA)

    def test_ac18_proceso_termina_con_error(self):
        self.run.return_value = salida(returncode=1, stderr="falló")
        with self.assertRaisesRegex(ErrorClienteIA, "código 1"):
            consultar("rol", "mensaje")

    def test_ac18_respuesta_con_is_error(self):
        self.run.return_value = respuesta_json(is_error=True, result="límite de uso alcanzado")
        with self.assertRaisesRegex(ErrorClienteIA, "límite de uso"):
            consultar("rol", "mensaje")

    def test_ac18_tiempo_excedido(self):
        self.run.side_effect = subprocess.TimeoutExpired(cmd="claude", timeout=120)
        with self.assertRaisesRegex(ErrorClienteIA, "no respondió"):
            consultar("rol", "mensaje")

    def test_ac18_falta_la_respuesta_estructurada(self):
        self.run.return_value = respuesta_json()
        with self.assertRaisesRegex(ErrorClienteIA, "estructurada"):
            consultar("rol", "mensaje", ESQUEMA)

    def test_ac18_salida_que_no_es_json(self):
        self.run.return_value = salida(stdout="no es json")
        with self.assertRaisesRegex(ErrorClienteIA, "no es JSON"):
            consultar("rol", "mensaje")

    def test_ac18_claude_no_instalado(self):
        self.run.side_effect = FileNotFoundError("claude")
        with self.assertRaisesRegex(ErrorClienteIA, "No se pudo ejecutar"):
            consultar("rol", "mensaje")


if __name__ == "__main__":
    unittest.main()

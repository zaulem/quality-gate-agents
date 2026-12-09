"""Pruebas del servidor y del cliente MCP (acceptance-criteria.md AC30 y AC31)."""
import json
import tempfile
import unittest
from pathlib import Path

from mcp_server.cliente import ErrorMCP, listar_especificaciones, obtener_especificacion
from mcp_server.servidor import CARPETA_CATALOGO, CatalogoInvalido, cargar_catalogo, crear_servidor


def especificaciones_reales():
    """Las especificaciones que hay en catalogo/, sin fijar cuántas son."""
    return [json.loads(a.read_text(encoding="utf-8")) for a in sorted(CARPETA_CATALOGO.glob("*.json"))]


class TestServidorMCP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = crear_servidor()

    def test_ac30_lista_las_especificaciones_del_catalogo(self):
        esperadas = sorted((e["id"], e["nombre"]) for e in especificaciones_reales())
        lista = listar_especificaciones(servidor=self.servidor)
        self.assertEqual(sorted((e["id"], e["nombre"]) for e in lista), esperadas)

    def test_ac30_entrega_la_especificacion_completa(self):
        for especificacion in especificaciones_reales():
            with self.subTest(id=especificacion["id"]):
                obtenida = obtener_especificacion(especificacion["id"], servidor=self.servidor)
                self.assertEqual(obtenida, especificacion)

    def test_ac31_id_inexistente(self):
        with self.assertRaises(ErrorMCP):
            obtener_especificacion("no-existe", servidor=self.servidor)

    def test_ac31_id_con_ruta_no_lee_archivos(self):
        for intento in ("../README", "../../CLAUDE.md", "catalogo/tarifa-envio.json"):
            with self.subTest(intento=intento), self.assertRaises(ErrorMCP):
                obtener_especificacion(intento, servidor=self.servidor)

    def test_ac30_por_proceso_separado(self):
        # Como lo usará el orquestador: el servidor corre en otro proceso (stdio)
        ids = {e["id"] for e in listar_especificaciones()}
        self.assertEqual(ids, {e["id"] for e in especificaciones_reales()})


class TestValidacionDelCatalogo(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.carpeta = Path(self._temporal.name)
        self.valida = especificaciones_reales()[0]

    def tearDown(self):
        self._temporal.cleanup()

    def escribir(self, nombre, contenido):
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido)
        (self.carpeta / nombre).write_text(texto, encoding="utf-8")

    def test_catalogo_real_es_valido(self):
        self.assertEqual(len(cargar_catalogo()), len(especificaciones_reales()))

    def test_id_repetido(self):
        self.escribir("a.json", self.valida)
        self.escribir("b.json", self.valida)
        with self.assertRaises(CatalogoInvalido):
            crear_servidor(self.carpeta)

    def test_campo_obligatorio_faltante(self):
        incompleta = {k: v for k, v in self.valida.items() if k != "firma"}
        self.escribir("a.json", incompleta)
        with self.assertRaisesRegex(CatalogoInvalido, "firma"):
            crear_servidor(self.carpeta)

    def test_criterio_sin_id(self):
        rota = dict(self.valida, criterios=[{"descripcion": "sin id"}])
        self.escribir("a.json", rota)
        with self.assertRaises(CatalogoInvalido):
            crear_servidor(self.carpeta)

    def test_json_roto(self):
        self.escribir("a.json", "{ no es json")
        with self.assertRaises(CatalogoInvalido):
            crear_servidor(self.carpeta)


if __name__ == "__main__":
    unittest.main()

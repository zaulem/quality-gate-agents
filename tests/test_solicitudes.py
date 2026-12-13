"""Pruebas de las peticiones libres (acceptance-criteria.md AC49 a AC51)."""
import json
import tempfile
import unittest
from pathlib import Path

from nucleo.solicitudes import es_libre, guardar, validar

BORRADOR = {
    "nombre": "Costo de envío por peso",
    "firma": "calcular_envio(peso_kg: float) -> float",
    "descripcion": "Calcula el costo de un envío según el peso en kilos.",
    "reglas": ["Hasta 1 kg cuesta 3.50.", "Un peso de 0 o negativo lanza ValueError."],
}


def borrador(**cambios):
    return dict(BORRADOR, **cambios)


class TestValidar(unittest.TestCase):
    def test_ac49_borrador_valido(self):
        self.assertEqual(validar(BORRADOR), [])

    def test_ac49_firmas_invalidas(self):
        for firma in ("", "no es una firma", "calcular(peso:", "class Envio()", "if(x)", "_privada(x)",
                      "f(x):\n    pass\nimport os\ndef g()", "f(x)" + "y" * 200):
            with self.subTest(firma=firma[:30]):
                self.assertTrue(any(e.startswith("Firma") for e in validar(borrador(firma=firma))))

    def test_ac49_firmas_validas(self):
        for firma in ("doble(x)", "dividir(a: int, b: int = 1) -> float", "unir(*partes: str, separador=',') -> str"):
            with self.subTest(firma=firma):
                self.assertEqual(validar(borrador(firma=firma)), [])

    def test_ac49_largos_y_reglas(self):
        errores = validar(borrador(nombre="ab", descripcion="corta", reglas=["ok"]))
        self.assertEqual([e.split(":")[0] for e in errores], ["Nombre", "Descripción", "Regla 1"])
        self.assertTrue(any(e.startswith("Reglas") for e in validar(borrador(reglas=[]))))
        self.assertTrue(any(e.startswith("Reglas") for e in validar(borrador(reglas=["Una regla."] * 16))))

    def test_ac49_ignora_espacios_alrededor(self):
        self.assertEqual(validar(borrador(nombre="   Costo   ", firma="  doble(x)  ")), [])


class TestGuardar(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name) / "solicitudes"

    def test_ac50_guarda_con_id_y_modulo_derivados(self):
        guardada = guardar(BORRADOR, self.carpeta)
        self.assertEqual((guardada["id"], guardada["modulo"]), ("libre-001", "libre_001.py"))
        self.assertEqual(guardada["criterios"], [
            {"id": "AC01", "descripcion": "Hasta 1 kg cuesta 3.50."},
            {"id": "AC02", "descripcion": "Un peso de 0 o negativo lanza ValueError."},
        ])
        self.assertEqual(guardada["ejemplos"], [])
        en_disco = json.loads((self.carpeta / "libre-001.json").read_text(encoding="utf-8"))
        self.assertEqual(en_disco, guardada)

    def test_ac50_numera_desde_el_mayor_y_no_sobrescribe(self):
        self.carpeta.mkdir()
        (self.carpeta / "libre-007.json").write_text("{}", encoding="utf-8")
        (self.carpeta / "otro.json").write_text("{}", encoding="utf-8")
        self.assertEqual(guardar(BORRADOR, self.carpeta)["id"], "libre-008")
        self.assertEqual(guardar(BORRADOR, self.carpeta)["id"], "libre-009")
        self.assertEqual((self.carpeta / "libre-007.json").read_text(encoding="utf-8"), "{}")

    def test_ac50_el_texto_no_se_usa_como_ruta(self):
        guardada = guardar(borrador(nombre="../../CLAUDE", firma="leer(ruta: str) -> str"), self.carpeta)
        self.assertEqual(guardada["id"], "libre-001")
        self.assertEqual([a.name for a in self.carpeta.iterdir()], ["libre-001.json"])

    def test_ac50_borrador_invalido(self):
        with self.assertRaises(ValueError):
            guardar(borrador(reglas=[]), self.carpeta)
        self.assertFalse(self.carpeta.exists())


class TestEsLibre(unittest.TestCase):
    def test_ac51_distingue_peticiones_libres(self):
        self.assertTrue(es_libre("libre-001"))
        for identificador in ("tarifa-envio", "comparar-versiones", "validar-fecha", "librería"):
            with self.subTest(id=identificador):
                self.assertFalse(es_libre(identificador))


if __name__ == "__main__":
    unittest.main()

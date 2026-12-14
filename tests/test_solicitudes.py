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
        self.assertEqual((guardada["id"], guardada["modulo"]), ("calcular-envio-001-libre", "calcular_envio_001.py"))
        self.assertEqual(guardada["criterios"], [
            {"id": "AC01", "descripcion": "Hasta 1 kg cuesta 3.50."},
            {"id": "AC02", "descripcion": "Un peso de 0 o negativo lanza ValueError."},
        ])
        self.assertEqual(guardada["ejemplos"], [])
        en_disco = json.loads((self.carpeta / "calcular-envio-001-libre.json").read_text(encoding="utf-8"))
        self.assertEqual(en_disco, guardada)

    def test_ac50_numera_desde_el_mayor_y_no_sobrescribe(self):
        self.carpeta.mkdir()
        (self.carpeta / "libre-007.json").write_text("{}", encoding="utf-8")
        (self.carpeta / "otro.json").write_text("{}", encoding="utf-8")
        # Una sola numeración: sigue al formato anterior (libre-007) y al actual.
        self.assertEqual(guardar(BORRADOR, self.carpeta)["id"], "calcular-envio-008-libre")
        self.assertEqual(guardar(borrador(firma="doble(x)"), self.carpeta)["id"], "doble-009-libre")
        self.assertEqual((self.carpeta / "libre-007.json").read_text(encoding="utf-8"), "{}")

    def test_ac50_nombre_sin_tildes_y_recortado(self):
        casos = [("año_bisiesto(a: int) -> bool", "ano-bisiesto-001-libre", "ano_bisiesto_001.py"),
                 ("Contar__Vocales(t)", "contar-vocales-002-libre", "contar_vocales_002.py"),
                 ("ñ(x)", "n-003-libre", "n_003.py"),
                 ("é_(x)", "e-004-libre", "e_004.py"),
                 ("ω(x)", "funcion-005-libre", "funcion_005.py"),
                 ("a" * 60 + "(x)", "a" * 40 + "-006-libre", "a" * 40 + "_006.py"),
                 # test_*.py es una prueba para el sandbox: el módulo no puede empezar así.
                 ("test_clave(c: str) -> bool", "funcion-test-clave-007-libre", "funcion_test_clave_007.py"),
                 ("testear(x)", "funcion-testear-008-libre", "funcion_testear_008.py"),
                 ("contest(x)", "contest-009-libre", "contest_009.py")]
        for firma, identificador, modulo in casos:
            with self.subTest(firma=firma[:20]):
                guardada = guardar(borrador(firma=firma), self.carpeta)
                self.assertEqual((guardada["id"], guardada["modulo"]), (identificador, modulo))
                self.assertTrue((self.carpeta / f"{identificador}.json").is_file())

    def test_ac50_el_texto_no_se_usa_como_ruta(self):
        guardada = guardar(borrador(nombre="../../CLAUDE", firma="leer(ruta: str) -> str"), self.carpeta)
        self.assertEqual(guardada["id"], "leer-001-libre")
        self.assertEqual([a.name for a in self.carpeta.iterdir()], ["leer-001-libre.json"])

    def test_ac50_borrador_invalido(self):
        with self.assertRaises(ValueError):
            guardar(borrador(reglas=[]), self.carpeta)
        self.assertFalse(self.carpeta.exists())


class TestEsLibre(unittest.TestCase):
    def test_ac51_distingue_peticiones_libres(self):
        for identificador in ("libre-001", "calcular-envio-005-libre"):
            with self.subTest(id=identificador):
                self.assertTrue(es_libre(identificador))
        for identificador in ("tarifa-envio", "comparar-versiones", "validar-fecha", "librería", "libreta"):
            with self.subTest(id=identificador):
                self.assertFalse(es_libre(identificador))


if __name__ == "__main__":
    unittest.main()

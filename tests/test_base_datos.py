"""Pruebas de la base de datos (acceptance-criteria.md AC32, AC63 y RN-07)."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from nucleo.base_datos import (
    _agregar_columnas_faltantes,
    conectar,
    guardar_ejecucion,
    listar_ejecuciones,
    obtener_ejecucion,
    registrar_decision,
)

FECHA = "2026-12-09T10:00:00"


def ejecucion(**cambios):
    datos = {
        "especificacion_id": "tarifa-envio", "modo": "con_controles", "modelo": "sonnet",
        "estado": "completada", "fecha": FECHA, "duracion_segundos": 42.5, "llamadas_modelo": 3,
        "codigo": "def f(): pass", "pruebas": "import unittest", "pruebas_total": 10,
        "pruebas_fallidas": 0, "cobertura": 92.0, "mutantes_total": 0, "mutantes_detectados": 0,
        "mutacion": None, "respuesta_revisor": {"veredicto_revisor": "cumple", "problemas": []},
        "veredicto": "revision_humana",
        "reglas_evaluadas": [{"regla": "RN-05.11", "resultado": "no_cumple", "detalle": "x"}],
        "ocultas_total": 17, "ocultas_fallidas": 2,
    }
    datos.update(cambios)
    return datos


class TestBaseDatos(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.ruta = Path(self._temporal.name) / "prueba.db"

    def tearDown(self):
        self._temporal.cleanup()

    def test_ac32_guarda_y_lee_conservando_nulos_y_json(self):
        identificador = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        leida = obtener_ejecucion(identificador, ruta=self.ruta)
        self.assertIsNone(leida["mutacion"])
        self.assertIsNone(leida["plan"])
        self.assertEqual(leida["cobertura"], 92.0)
        self.assertEqual(leida["respuesta_revisor"]["veredicto_revisor"], "cumple")
        self.assertEqual(leida["reglas_evaluadas"][0]["regla"], "RN-05.11")
        self.assertIsNone(leida["decision_humana"])

    def test_ac39_guarda_los_mutantes_sobrevivientes(self):
        sobrevivientes = ["línea 43: <= → <"]
        identificador = guardar_ejecucion(ejecucion(mutantes_sobrevivientes=sobrevivientes), ruta=self.ruta)
        self.assertEqual(obtener_ejecucion(identificador, ruta=self.ruta)["mutantes_sobrevivientes"], sobrevivientes)

    def test_ac32_ejecucion_con_error_sin_veredicto(self):
        identificador = guardar_ejecucion(
            {"especificacion_id": "tarifa-envio", "modo": "sin_controles", "modelo": "sonnet",
             "estado": "error", "motivo_error": "Claude no respondió", "fecha": FECHA,
             "duracion_segundos": 5.0, "llamadas_modelo": 1},
            ruta=self.ruta,
        )
        leida = obtener_ejecucion(identificador, ruta=self.ruta)
        self.assertEqual(leida["estado"], "error")
        self.assertIsNone(leida["veredicto"])
        self.assertIsNone(leida["respuesta_revisor"])

    def test_ac32_lista_de_la_mas_reciente_a_la_mas_antigua(self):
        primera = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        segunda = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        self.assertEqual([e["id"] for e in listar_ejecuciones(ruta=self.ruta)], [segunda, primera])

    def test_ac32_rechaza_valores_invalidos(self):
        for campo, valor in [("modo", "otro"), ("estado", "pendiente"), ("veredicto", "quizas")]:
            with self.subTest(campo=campo), self.assertRaises(sqlite3.IntegrityError):
                guardar_ejecucion(ejecucion(**{campo: valor}), ruta=self.ruta)

    def test_rn07_registra_la_decision_humana(self):
        identificador = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        registrar_decision(identificador, "aprobado", "Samuel", FECHA, "Revisado", ruta=self.ruta)
        decision = obtener_ejecucion(identificador, ruta=self.ruta)["decision_humana"]
        self.assertEqual(decision["decision"], "aprobado")
        self.assertEqual(decision["quien"], "Samuel")

    def test_rn07_solo_en_revision_humana(self):
        identificador = guardar_ejecucion(ejecucion(veredicto="aceptado"), ruta=self.ruta)
        with self.assertRaises(ValueError):
            registrar_decision(identificador, "aprobado", "Samuel", FECHA, ruta=self.ruta)

    def test_rn07_una_sola_decision(self):
        identificador = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        registrar_decision(identificador, "aprobado", "Samuel", FECHA, ruta=self.ruta)
        with self.assertRaises(ValueError):
            registrar_decision(identificador, "rechazado", "Samuel", FECHA, ruta=self.ruta)

    def test_rn07_unique_tambien_en_la_base_de_datos(self):
        identificador = guardar_ejecucion(ejecucion(), ruta=self.ruta)
        insertar = ("INSERT INTO decisiones_humanas (ejecucion_id, decision, quien, fecha)"
                    " VALUES (?, 'aprobado', 'Samuel', ?)")
        with closing(conectar(self.ruta)) as conexion:
            conexion.execute(insertar, (identificador, FECHA))
            with self.assertRaises(sqlite3.IntegrityError):
                conexion.execute(insertar, (identificador, FECHA))

    def test_llaves_foraneas_activas(self):
        with closing(conectar(self.ruta)) as conexion, self.assertRaises(sqlite3.IntegrityError):
            conexion.execute(
                "INSERT INTO decisiones_humanas (ejecucion_id, decision, quien, fecha)"
                " VALUES (999, 'aprobado', 'Samuel', ?)",
                (FECHA,),
            )

    def test_decision_para_ejecucion_inexistente(self):
        with self.assertRaises(ValueError):
            registrar_decision(999, "aprobado", "Samuel", FECHA, ruta=self.ruta)


class TestCopiaDeLaEspecificacion(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.ruta = Path(temporal.name) / "prueba.db"

    def test_ac63_guarda_y_lee_la_copia(self):
        copia = {"id": "libre-001", "nombre": "Costo de envío", "criterios": [{"id": "AC01", "descripcion": "ñ"}]}
        leida = obtener_ejecucion(guardar_ejecucion(ejecucion(especificacion=copia), ruta=self.ruta), ruta=self.ruta)
        self.assertEqual(leida["especificacion"], copia)
        sin_copia = obtener_ejecucion(guardar_ejecucion(ejecucion(), ruta=self.ruta), ruta=self.ruta)
        self.assertIsNone(sin_copia["especificacion"])

    def test_ac63_una_base_anterior_recibe_la_columna_sin_perder_datos(self):
        # Una base como las de antes: sin la columna especificacion.
        with closing(sqlite3.connect(self.ruta)) as conexion, conexion:
            conexion.execute("CREATE TABLE ejecuciones (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                             "especificacion_id TEXT NOT NULL, modo TEXT NOT NULL, modelo TEXT NOT NULL, "
                             "estado TEXT NOT NULL, motivo_error TEXT, fecha TEXT NOT NULL, "
                             "duracion_segundos REAL NOT NULL, llamadas_modelo INTEGER NOT NULL, plan TEXT, "
                             "codigo TEXT, pruebas TEXT, pruebas_total INTEGER, pruebas_fallidas INTEGER, "
                             "salida_pruebas TEXT, cobertura REAL, mutantes_total INTEGER, "
                             "mutantes_detectados INTEGER, mutacion REAL, mutantes_sobrevivientes TEXT, "
                             "respuesta_revisor TEXT, veredicto TEXT, reglas_evaluadas TEXT, "
                             "ocultas_total INTEGER, ocultas_fallidas INTEGER)")
            conexion.execute("INSERT INTO ejecuciones (especificacion_id, modo, modelo, estado, fecha, "
                             "duracion_segundos, llamadas_modelo, veredicto, ocultas_total, ocultas_fallidas) "
                             "VALUES ('tarifa-envio', 'con_controles', 'sonnet', 'completada', ?, 54.3, 3, "
                             "'aceptado', 17, 0)", (FECHA,))
        anteriores = listar_ejecuciones(ruta=self.ruta)
        self.assertEqual(len(anteriores), 1)
        self.assertIsNone(anteriores[0]["especificacion"])
        self.assertEqual((anteriores[0]["duracion_segundos"], anteriores[0]["ocultas_total"]), (54.3, 17))
        # La base sigue sirviendo para guardar ejecuciones nuevas, con copia.
        nueva = guardar_ejecucion(ejecucion(especificacion={"id": "tarifa-envio"}), ruta=self.ruta)
        self.assertEqual(obtener_ejecucion(nueva, ruta=self.ruta)["especificacion"], {"id": "tarifa-envio"})
        self.assertEqual(len(listar_ejecuciones(ruta=self.ruta)), 2)

    def test_ac63_otra_conexion_agrego_la_columna_al_mismo_tiempo(self):
        guardar_ejecucion(ejecucion(), ruta=self.ruta)  # base ya al día
        # Simula la carrera: la lectura dice que falta, pero otra conexión ya la agregó.
        with closing(sqlite3.connect(self.ruta)) as conexion:
            conexion.row_factory = sqlite3.Row
            original = conexion.execute

            class Conexion:
                def execute(self, sql, *args):
                    if sql.startswith("PRAGMA"):
                        return [{"name": "id"}]
                    return original(sql, *args)

                def commit(self):
                    conexion.commit()

            _agregar_columnas_faltantes(Conexion())  # no lanza "duplicate column name"
        self.assertEqual(len(listar_ejecuciones(ruta=self.ruta)), 1)


if __name__ == "__main__":
    unittest.main()

"""Pruebas de la interfaz (acceptance-criteria.md AC42 a AC46).

Usan AppTest de Streamlit, sin navegador. El orquestador y el servidor MCP se
simulan y la base de datos es temporal; lo visual se verifica a mano.
"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import streamlit as st
from streamlit.testing.v1 import AppTest

from mcp_server import cliente
from nucleo import base_datos, orquestador

RAIZ = Path(__file__).resolve().parents[1]
PAGINAS = RAIZ / "app" / "paginas"
TIEMPO = 30  # segundos por corrida de la página

ESPECIFICACION = {
    "id": "doble", "nombre": "Doble de un número", "modulo": "doble.py", "firma": "doble(x: int) -> int",
    "descripcion": "Devuelve el doble.", "criterios": [{"id": "AC01", "descripcion": "Devuelve el doble"}],
}
REGLAS = [{"regla": f"RN-05.{n}", "resultado": "cumple", "detalle": "Bien"} for n in range(1, 12)]
REVISION = {"veredicto_revisor": "cumple", "resumen": "Bien.", "problemas": [],
            "criterios": [{"id": "AC01", "cubierto": True, "prueba": "test_ac01_doble", "comentario": "Ok"}]}


def ejecucion(**cambios):
    datos = {
        "especificacion_id": "doble", "modo": "con_controles", "modelo": "sonnet", "estado": "completada",
        "fecha": "2026-12-09T10:00:00", "duracion_segundos": 40.0, "llamadas_modelo": 3, "plan": "Plan",
        "codigo": "def doble(x):\n    return x + x\n", "pruebas": "import unittest", "pruebas_total": 1,
        "pruebas_fallidas": 0, "salida_pruebas": "OK", "cobertura": 100.0, "mutantes_total": 1,
        "mutantes_detectados": 1, "mutacion": 100.0, "mutantes_sobrevivientes": [],
        "respuesta_revisor": REVISION, "veredicto": "aceptado", "reglas_evaluadas": REGLAS,
        "ocultas_total": 2, "ocultas_fallidas": 0,
    }
    datos.update(cambios)
    return base_datos.guardar_ejecucion(datos)


class BaseInterfaz(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        for parche in (
            mock.patch.object(base_datos, "RUTA_BD", Path(temporal.name) / "prueba.db"),
            mock.patch.object(cliente, "listar_especificaciones",
                              return_value=[{"id": "doble", "nombre": ESPECIFICACION["nombre"]}]),
            mock.patch.object(cliente, "obtener_especificacion", return_value=ESPECIFICACION),
        ):
            parche.start()
            self.addCleanup(parche.stop)
        st.cache_data.clear()

    def pagina(self, nombre):
        app = AppTest.from_file(str(PAGINAS / f"{nombre}.py"), default_timeout=TIEMPO)
        return app.run()

    def sin_errores(self, app):
        self.assertEqual(len(app.exception), 0, [e.value for e in app.exception])


class TestPaginas(BaseInterfaz):
    def test_ac42_cada_pagina_carga_sin_errores(self):
        for con_datos in (False, True):
            if con_datos:
                ejecucion()
                ejecucion(modo="sin_controles", pruebas_total=None, cobertura=None, mutacion=None,
                          respuesta_revisor=None, reglas_evaluadas=None, salida_pruebas=None)
                ejecucion(estado="error", motivo_error="Claude no respondió", veredicto=None, codigo=None)
            for nombre in ("ejecutar", "historial", "comparacion"):
                with self.subTest(pagina=nombre, con_datos=con_datos):
                    self.sin_errores(self.pagina(nombre))

    def test_ac42_la_entrada_carga_con_la_navegacion(self):
        app = AppTest.from_file(str(RAIZ / "app" / "principal.py"), default_timeout=TIEMPO).run()
        self.sin_errores(app)
        self.assertEqual(app.header[0].value, "Ejecutar")


class TestEjecutar(BaseInterfaz):
    def test_ac43_llama_al_orquestador_y_muestra_el_resultado(self):
        def ejecutar_simulado(especificacion_id, modo, al_avanzar):
            al_avanzar("Planificador: preparando el plan…")
            al_avanzar("Pruebas de mutación: 1 de 2")
            al_avanzar("Pruebas de mutación: 2 de 2")
            return base_datos.obtener_ejecucion(ejecucion(modo=modo))

        with mock.patch.object(orquestador, "ejecutar", side_effect=ejecutar_simulado) as simulado:
            app = self.pagina("ejecutar")
            # En el navegador cada cambio de un control vuelve a correr la página antes del clic.
            app.radio(key="modo").set_value("sin_controles").run()
            app.button[0].click().run()
        self.sin_errores(app)
        simulado.assert_called_once()
        self.assertEqual(simulado.call_args.args, ("doble", "sin_controles"))
        self.assertIn("Ejecución 1 · doble · sin controles", app.subheader[0].value)
        # La mutación ocupa una sola línea en el avance, con el último valor.
        self.assertEqual(app.session_state["avance"],
                         ["Planificador: preparando el plan…", "Pruebas de mutación: 2 de 2"])

    def test_ac43_un_error_se_muestra_sin_romper_la_pagina(self):
        with mock.patch.object(orquestador, "ejecutar", side_effect=RuntimeError("MCP caído")):
            app = self.pagina("ejecutar")
            app.button[0].click().run()
        self.sin_errores(app)
        self.assertTrue(any("MCP caído" in e.value for e in app.error))
        self.assertFalse(app.session_state["ejecutando"])


class TestHistorial(BaseInterfaz):
    def test_ac44_lista_y_muestra_el_detalle_elegido(self):
        ejecucion()
        segunda = ejecucion(veredicto="rechazado", especificacion_id="otra")
        app = self.pagina("historial")
        self.assertEqual(len(app.dataframe[0].value), 2)
        app.selectbox(key="ejecucion_elegida").set_value(segunda).run()
        self.sin_errores(app)
        self.assertIn(f"Ejecución {segunda} · otra", app.subheader[0].value)

    def test_ac45_formulario_solo_en_revision_humana_pendiente(self):
        aceptada = ejecucion()
        pendiente = ejecucion(veredicto="revision_humana")
        app = self.pagina("historial")
        app.selectbox(key="ejecucion_elegida").set_value(aceptada).run()
        self.assertEqual(len(app.text_input), 0)

        app.selectbox(key="ejecucion_elegida").set_value(pendiente).run()
        app.text_input[0].input("Samuel")
        app.radio[0].set_value("Rechazar")
        app.button[0].click().run()
        self.sin_errores(app)
        decision = base_datos.obtener_ejecucion(pendiente)["decision_humana"]
        self.assertEqual((decision["decision"], decision["quien"]), ("rechazado", "Samuel"))
        self.assertEqual(len(app.text_input), 0)  # ya decidida: el formulario desaparece

    def test_ac45_exige_quien_decide(self):
        pendiente = ejecucion(veredicto="revision_humana")
        app = self.pagina("historial")
        app.selectbox(key="ejecucion_elegida").set_value(pendiente).run()
        app.button[0].click().run()
        self.assertTrue(any("quién" in e.value for e in app.error))
        self.assertIsNone(base_datos.obtener_ejecucion(pendiente)["decision_humana"])


class TestComparacion(BaseInterfaz):
    def test_ac46_muestra_los_dos_modos(self):
        ejecucion(veredicto="rechazado", ocultas_fallidas=0)
        ejecucion(modo="sin_controles", ocultas_fallidas=1)
        app = self.pagina("comparacion")
        self.sin_errores(app)
        self.assertEqual([s.value for s in app.subheader], ["Con controles", "Sin controles"])
        valores = {}
        for metrica in app.metric:
            valores.setdefault(metrica.label, []).append(metrica.value)
        self.assertEqual(valores["Rechazos de código correcto"], ["1", "0"])
        self.assertEqual(valores["Defectos escapados"], ["0", "1"])
        self.assertEqual(len(app.warning), 1)  # pocas corridas


if __name__ == "__main__":
    unittest.main()

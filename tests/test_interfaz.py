"""Pruebas de la interfaz (acceptance-criteria.md AC42 a AC48 y AC58 a AC62).

Usan AppTest de Streamlit, sin navegador. El orquestador y el servidor MCP se
simulan y la base de datos es temporal; lo visual se verifica a mano.
"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import streamlit as st
from streamlit.testing.v1 import AppTest

from agentes import asistente
from agentes.cliente_llm import ErrorClienteIA
from mcp_server import cliente
from nucleo import base_datos, orquestador, solicitudes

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
            mock.patch.object(solicitudes, "CARPETA_SOLICITUDES", Path(temporal.name) / "solicitudes"),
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
            for nombre in ("generar", "experimento", "historial", "comparacion"):
                with self.subTest(pagina=nombre, con_datos=con_datos):
                    self.sin_errores(self.pagina(nombre))

    def test_ac42_la_entrada_carga_con_la_navegacion(self):
        app = AppTest.from_file(str(RAIZ / "app" / "principal.py"), default_timeout=TIEMPO).run()
        self.sin_errores(app)
        self.assertEqual(app.header[0].value, "Generar")


class TestExperimento(BaseInterfaz):
    def test_ac43_llama_al_orquestador_y_muestra_el_resultado(self):
        def ejecutar_simulado(especificacion_id, modo, al_avanzar):
            for texto in ("Obteniendo la especificación del servidor MCP…", "Planificador: preparando el plan…",
                          "Implementador: escribiendo el código y las pruebas…",
                          "Pruebas ocultas: midiendo el resultado para la comparación…", "Guardando la ejecución…"):
                al_avanzar(texto)
            return base_datos.obtener_ejecucion(ejecucion(modo=modo))

        with mock.patch.object(orquestador, "ejecutar", side_effect=ejecutar_simulado) as simulado:
            app = self.pagina("experimento")
            # En el navegador cada cambio de un control vuelve a correr la página antes del clic.
            app.radio(key="modo").set_value("sin_controles").run()
            app.button[0].click().run()
        self.sin_errores(app)
        simulado.assert_called_once()
        self.assertEqual(simulado.call_args.args, ("doble", "sin_controles"))
        self.assertIn("Ejecución 1 · doble · sin controles", app.subheader[0].value)
        self.assertEqual([estado for _, estado in app.session_state["etapas"]], ["hecha"] * 5)
        # Las pruebas ocultas no se muestran al terminar: no influyen en el veredicto.
        self.assertFalse(any("Pruebas ocultas" in i.value for i in app.info))

    def test_ac43_las_etapas_que_no_hicieron_falta_se_marcan_omitidas(self):
        def ejecutar_simulado(especificacion_id, modo, al_avanzar):
            # Rechazo seguro: no hay mutación ni revisor (RN-05).
            for texto in ("Obteniendo la especificación del servidor MCP…", "Planificador: preparando el plan…",
                          "Implementador: escribiendo el código y las pruebas…",
                          "Ejecutando las pruebas y midiendo la cobertura…",
                          "Control de calidad: aplicando las reglas…",
                          "Pruebas ocultas: midiendo el resultado para la comparación…", "Guardando la ejecución…"):
                al_avanzar(texto)
            return base_datos.obtener_ejecucion(ejecucion(veredicto="rechazado"))

        with mock.patch.object(orquestador, "ejecutar", side_effect=ejecutar_simulado):
            app = self.pagina("experimento")
            app.button[0].click().run()
        self.sin_errores(app)
        estados = dict(app.session_state["etapas"])
        self.assertEqual((estados["Pruebas de mutación"], estados["Revisor"]), ("omitida", "omitida"))
        self.assertEqual(estados["Control de calidad"], "hecha")

    def test_ac43_un_error_se_muestra_sin_romper_la_pagina(self):
        with mock.patch.object(orquestador, "ejecutar", side_effect=RuntimeError("MCP caído")):
            app = self.pagina("experimento")
            app.button[0].click().run()
        self.sin_errores(app)
        self.assertTrue(any("MCP caído" in e.value for e in app.error))
        self.assertFalse(app.session_state["ejecutando"])
        self.assertEqual(app.session_state["etapas"][0][1], "fallida")


    def test_ac70_al_cambiar_la_eleccion_desaparece_el_error_anterior(self):
        with mock.patch.object(orquestador, "ejecutar", side_effect=RuntimeError("MCP caído")):
            app = self.pagina("experimento")
            app.button[0].click().run()
        self.assertTrue(any("MCP caído" in e.value for e in app.error))
        app.radio(key="modo").set_value("sin_controles").run()
        self.sin_errores(app)
        self.assertFalse(any("MCP caído" in e.value for e in app.error))
        self.assertNotIn("etapas", app.session_state)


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


    def test_ac68_indica_que_revisar_si_la_mutacion_no_es_medible(self):
        sin_mutacion = ejecucion(veredicto="revision_humana", mutantes_total=0, mutantes_detectados=0, mutacion=None,
                                 reglas_evaluadas=[{"regla": "RN-05.11", "resultado": "no_cumple", "detalle": "x"}])
        otra = ejecucion(veredicto="revision_humana")
        app = self.pagina("historial")
        app.selectbox(key="ejecucion_elegida").set_value(sin_mutacion).run()
        self.sin_errores(app)
        self.assertTrue(any("pestaña Pruebas" in i.value for i in app.info))
        self.assertIn("ingrese su nombre o correo", app.text_input[0].label)
        app.selectbox(key="ejecucion_elegida").set_value(otra).run()
        self.assertFalse(any("pestaña Pruebas" in i.value for i in app.info))


class TestComparacion(BaseInterfaz):
    def test_ac69_solo_cuenta_el_modelo_configurado(self):
        ejecucion(veredicto="rechazado", ocultas_fallidas=0)
        ejecucion(modelo="opus", veredicto="rechazado", ocultas_fallidas=0)
        ejecucion(modelo="opus", modo="sin_controles", ocultas_fallidas=1)
        app = self.pagina("comparacion")
        self.sin_errores(app)
        valores = {}
        for metrica in app.metric:
            valores.setdefault(metrica.label, []).append(metrica.value)
        self.assertEqual(valores["Ejecuciones"], ["1", "0"])  # con: la de sonnet; sin: la de opus no cuenta
        self.assertTrue(any("2 ejecuciones de otros modelos" in c.value for c in app.caption))

    def test_ac46_muestra_los_dos_modos(self):
        ejecucion(veredicto="rechazado", ocultas_fallidas=0)
        ejecucion(modo="sin_controles", ocultas_fallidas=1)
        app = self.pagina("comparacion")
        self.sin_errores(app)
        self.assertEqual([s.value for s in app.subheader][:2], ["Con controles", "Sin controles"])
        valores = {}
        for metrica in app.metric:
            valores.setdefault(metrica.label, []).append(metrica.value)
        self.assertEqual(valores["Rechazos de código correcto"], ["1", "0"])
        self.assertEqual(valores["Defectos escapados"], ["0", "1"])
        self.assertEqual(len(app.warning), 1)  # pocas corridas

    def test_ac48_conclusion_tabla_y_ejecuciones_a_revisar(self):
        for _ in range(3):
            ejecucion(llamadas_modelo=3, duracion_segundos=50.0)
            ejecucion(modo="sin_controles", llamadas_modelo=2, duracion_segundos=40.0)
        escapado = ejecucion(modo="sin_controles", ocultas_fallidas=1, llamadas_modelo=2, duracion_segundos=40.0)
        app = self.pagina("comparacion")
        self.sin_errores(app)
        conclusion = app.success[0].value
        self.assertIn("defectos escapados: **1** sin controles y **0** con controles", conclusion)
        self.assertIn("rechazaron **0** códigos correctos", conclusion)
        self.assertIn("**+25 %** de tiempo y **+50 %** de consultas", conclusion)
        tabla = app.dataframe[0].value
        self.assertEqual(list(tabla["Ejecuciones"]), [3, 4])
        # 3 frente a 4 corridas: desbalanceadas, pero no pocas.
        self.assertEqual(len(app.warning), 1)
        self.assertIn("desbalanceadas", app.warning[0].value)
        self.assertTrue(any(f"Ejecución {escapado} · doble" in m.value for m in app.markdown))
        self.assertEqual(app.button[0].key, f"ver_{escapado}")

    def test_ac48_sin_los_dos_modos_no_hay_conclusion(self):
        ejecucion()
        app = self.pagina("comparacion")
        self.sin_errores(app)
        self.assertEqual(len(app.success), 0)
        self.assertTrue(any("dos modos" in i.value for i in app.info))


class TestHistorialFiltros(BaseInterfaz):
    def test_ac47_filtra_por_especificacion_modo_y_resultado(self):
        ejecucion()
        ejecucion(modo="sin_controles")
        ejecucion(especificacion_id="otra", veredicto="rechazado")
        app = self.pagina("historial")
        self.assertEqual(len(app.dataframe[0].value), 3)
        app.selectbox(key="filtro_modo").set_value("sin_controles").run()
        self.assertEqual(len(app.dataframe[0].value), 1)
        app.selectbox(key="filtro_modo").set_value("Todas").run()
        app.selectbox(key="filtro_especificacion").set_value("otra").run()
        app.selectbox(key="filtro_resultado").set_value("rechazado").run()
        self.sin_errores(app)
        self.assertEqual(list(app.dataframe[0].value["Especificación"]), ["otra"])
        app.selectbox(key="filtro_resultado").set_value("aceptado").run()
        self.assertTrue(any("Ninguna ejecución" in i.value for i in app.info))

    def test_ac47_explica_las_pruebas_ocultas_en_el_detalle(self):
        ejecucion(ocultas_fallidas=1)
        app = self.pagina("historial")
        self.sin_errores(app)
        aviso = app.warning[0].value
        self.assertIn("Pruebas ocultas: 1 de 2 pasan", aviso)
        self.assertIn("defecto escapado", aviso)


    def test_ac48_ver_detalle_lleva_a_la_ejecucion_en_el_historial(self):
        ejecucion()
        elegida = ejecucion(especificacion_id="otra")
        app = AppTest.from_file(str(PAGINAS / "historial.py"), default_timeout=TIEMPO)
        app.session_state["filtro_especificacion"] = "doble"  # un filtro que la ocultaría
        app.session_state["ir_a_ejecucion"] = elegida  # lo que deja el botón de la Comparación
        app.run()
        self.sin_errores(app)
        self.assertIn(f"Ejecución {elegida} · otra", app.subheader[0].value)
        self.assertEqual(len(app.dataframe[0].value), 2)


def boton(app, etiqueta):
    return next(b for b in app.button if b.label == etiqueta)


def llenar(app, firma="doble(x: int) -> int", regla="Devuelve el doble de x."):
    app.text_input(key="gen_nombre").input("Doble de un número")
    app.text_input(key="gen_firma").input(firma)
    app.text_area(key="gen_descripcion").input("Devuelve el doble del número recibido.")
    app.text_input(key="gen_regla_texto_1").input(regla)
    return app


class TestGenerar(BaseInterfaz):
    def setUp(self):
        super().setUp()
        self.llamadas = []

        def ejecutar_simulado(especificacion_id, modo, al_avanzar):
            self.llamadas.append((especificacion_id, modo))
            al_avanzar("Obteniendo la especificación del servidor MCP…")
            return base_datos.obtener_ejecucion(ejecucion(especificacion_id=especificacion_id, veredicto=self.veredicto,
                                                          ocultas_total=None, ocultas_fallidas=None))

        self.veredicto = "aceptado"
        parche = mock.patch.object(orquestador, "ejecutar", side_effect=ejecutar_simulado)
        parche.start()
        self.addCleanup(parche.stop)

    def test_ac58_aprobar_guarda_y_genera_con_controles(self):
        app = llenar(self.pagina("generar"))
        boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        self.assertEqual(self.llamadas, [("doble-001-libre", "con_controles")])
        guardada = solicitudes.CARPETA_SOLICITUDES / "doble-001-libre.json"
        self.assertTrue(guardada.is_file())
        self.assertIn("Ejecución 1 · doble-001-libre · con controles", app.subheader[0].value)
        # Aceptado: sin reintentos; "Nueva petición" arriba y abajo (AC66).
        self.assertEqual([b.label for b in app.button], ["Nueva petición", "Nueva petición"])

    def test_ac66_muestra_el_id_guardado_y_nueva_peticion_arriba(self):
        app = llenar(self.pagina("generar"))
        boton(app, "Aprobar y generar").click().run()
        self.assertTrue(any("doble-001-libre" in c.value and "Se guardó" in c.value for c in app.caption))
        self.assertEqual(app.button[0].key, "gen_nueva_arriba")
        app.button(key="gen_nueva_arriba").click().run()
        self.sin_errores(app)
        self.assertEqual(app.text_input(key="gen_firma").value, "")
        self.assertIn("Aprobar y generar", [b.label for b in app.button])

    def test_ac67_un_segundo_aprobar_con_una_ejecucion_en_curso_no_hace_nada(self):
        app = llenar(self.pagina("generar"))
        # El formulario sigue en pantalla, pero ya hay una ejecución en curso de otra solicitud.
        app.session_state["gen_fase"] = "ejecutar"
        app.session_state["gen_solicitud"] = dict(ESPECIFICACION, id="doble-001-libre")
        boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        self.assertFalse(solicitudes.CARPETA_SOLICITUDES.exists())  # no se guardó otra
        self.assertEqual(self.llamadas, [("doble-001-libre", "con_controles")])  # sigue la misma

    def test_ac59_no_aprueba_un_borrador_invalido(self):
        app = llenar(self.pagina("generar"), firma="esto no es una firma")
        boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        self.assertEqual(self.llamadas, [])
        self.assertTrue(any(e.value.startswith("Firma") for e in app.error))
        self.assertFalse(solicitudes.CARPETA_SOLICITUDES.exists())

    def test_ac59_reglas_se_quitan_desmarcan_y_agregan(self):
        app = llenar(self.pagina("generar"))
        boton(app, "Agregar regla").click().run()
        app.text_input(key="gen_regla_texto_2").input("Esta regla no aplica.")
        boton(app, "Agregar regla").click().run()
        app.text_input(key="gen_regla_texto_3").input("Esta regla se borra.")
        app.checkbox(key="gen_regla_incluir_2").uncheck()
        app.button(key="gen_quitar_3").click().run()
        self.assertEqual(len([t for t in app.text_input if t.key.startswith("gen_regla_texto_")]), 2)
        boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        guardada = solicitudes.CARPETA_SOLICITUDES / "doble-001-libre.json"
        criterios = __import__("json").loads(guardada.read_text(encoding="utf-8"))["criterios"]
        self.assertEqual(criterios, [{"id": "AC01", "descripcion": "Devuelve el doble de x."}])

    def test_ac61_tras_un_rechazo_generar_de_nuevo_y_ajustar(self):
        self.veredicto = "rechazado"
        app = llenar(self.pagina("generar"))
        boton(app, "Aprobar y generar").click().run()
        self.assertEqual([b.label for b in app.button],
                         ["Nueva petición", "Generar de nuevo", "Ajustar la especificación", "Nueva petición"])
        boton(app, "Generar de nuevo").click().run()
        self.sin_errores(app)
        self.assertEqual(self.llamadas, [("doble-001-libre", "con_controles")] * 2)  # misma solicitud
        boton(app, "Ajustar la especificación").click().run()
        self.sin_errores(app)
        self.assertEqual(app.text_input(key="gen_firma").value, "doble(x: int) -> int")
        self.assertEqual(app.text_input(key="gen_regla_texto_1").value, "Devuelve el doble de x.")
        boton(app, "Aprobar y generar").click().run()
        self.assertEqual(self.llamadas[-1], ("doble-002-libre", "con_controles"))  # solicitud nueva

    def test_ac61_un_error_tambien_permite_reintentar(self):
        orquestador.ejecutar.side_effect = RuntimeError("Claude no respondió")
        app = llenar(self.pagina("generar"))
        boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        self.assertTrue(any("Claude no respondió" in e.value for e in app.error))
        self.assertIn("Generar de nuevo", [b.label for b in app.button])

    def test_ac60_el_asistente_llena_el_formulario_y_marca_los_supuestos(self):
        propuesta = {"nombre": "Doble de un número", "firma": "doble(x: int) -> int",
                     "descripcion": "Devuelve el doble del número recibido.",
                     "reglas": [{"texto": "Devuelve x + x.", "supuesto": False},
                                {"texto": "Si x pasa de 1000, lanza ValueError.", "supuesto": True}]}
        with mock.patch.object(asistente, "proponer", return_value=propuesta) as proponer:
            app = self.pagina("generar")
            app.text_area(key="gen_idea").input("Una función que duplique un número")
            boton(app, "Proponer especificación").click().run()
            self.sin_errores(app)
            self.assertEqual(proponer.call_args.args, ("Una función que duplique un número",))
            self.assertEqual(app.text_input(key="gen_firma").value, "doble(x: int) -> int")
            reglas = [t.value for t in app.text_input if t.key.startswith("gen_regla_texto_")]
            self.assertEqual(reglas, ["Devuelve x + x.", "Si x pasa de 1000, lanza ValueError."])
            self.assertEqual(sum("Valor supuesto" in c.value for c in app.caption), 1)

            app.text_input(key="gen_comentario").input("El límite es 500")
            boton(app, "Pedir otra propuesta").click().run()
            self.sin_errores(app)
            self.assertEqual(proponer.call_args.kwargs["comentario"], "El límite es 500")
            self.assertEqual(proponer.call_args.kwargs["borrador"]["reglas"],
                             ["Devuelve x + x.", "Si x pasa de 1000, lanza ValueError."])

            boton(app, "Aprobar y generar").click().run()
        self.sin_errores(app)
        self.assertEqual(self.llamadas, [("doble-001-libre", "con_controles")])

    def test_ac60_si_el_asistente_falla_el_formulario_no_cambia(self):
        with mock.patch.object(asistente, "proponer", side_effect=ErrorClienteIA("tiempo límite")):
            app = llenar(self.pagina("generar"))
            app.text_area(key="gen_idea").input("Una función que duplique un número")
            boton(app, "Proponer especificación").click().run()
        self.sin_errores(app)
        self.assertTrue(any("tiempo límite" in e.value for e in app.error))
        self.assertEqual(app.text_input(key="gen_firma").value, "doble(x: int) -> int")

    def test_ac62_el_historial_marca_las_peticiones_libres(self):
        ejecucion(especificacion_id="libre-001", ocultas_total=None, ocultas_fallidas=None)
        app = self.pagina("historial")
        self.sin_errores(app)
        self.assertEqual(list(app.dataframe[0].value["Pruebas ocultas que fallan"]), ["fuera de la comparación"])
        self.assertTrue(any("fuera de la comparación" in c.value for c in app.caption))
        self.assertTrue(any("«libre»" in m.value and "Generar" in m.value for m in app.markdown))
        self.assertTrue(any("Generar" in i.value or "catálogo" in i.value for i in self.pagina("comparacion").info))


class TestNombreDeLaFuncion(BaseInterfaz):
    def test_ac65_el_historial_muestra_el_nombre_y_la_especificacion(self):
        copia = dict(ESPECIFICACION, id="libre-001", nombre="Costo de envío por peso")
        ejecucion(especificacion_id="libre-001", especificacion=copia, ocultas_total=None, ocultas_fallidas=None)
        antigua = ejecucion()  # anterior a la copia: sin especificación guardada
        app = self.pagina("historial")
        self.sin_errores(app)
        self.assertEqual(list(app.dataframe[0].value["Función"]), ["—", "Costo de envío por peso"])
        app.selectbox(key="ejecucion_elegida").set_value(1).run()
        self.sin_errores(app)
        self.assertIn("Costo de envío por peso", app.selectbox(key="ejecucion_elegida").format_func(1))
        self.assertTrue(any(m.value == "**Costo de envío por peso**" for m in app.markdown))
        app.selectbox(key="ejecucion_elegida").set_value(antigua).run()
        self.sin_errores(app)
        self.assertTrue(any("anterior a la copia" in i.value for i in app.info))


if __name__ == "__main__":
    unittest.main()

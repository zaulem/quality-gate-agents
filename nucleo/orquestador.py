"""Orquestador: coordina el flujo completo (architecture.md §3, api.md §7).

Una sola función ejecuta los dos modos de la comparación, así la única
diferencia entre ellos son los controles (RN-08). Las pruebas ocultas se
ejecutan al final y nunca se envían a los agentes (RN-03).

Uso por consola: python -m nucleo.orquestador <id> [--sin-controles]
"""
import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from agentes.cliente_llm import MODELO, ErrorClienteIA
from agentes.implementador import implementar
from agentes.planificador import planificar
from agentes.revisor import revisar
from mcp_server.cliente import obtener_especificacion
from nucleo import base_datos
from nucleo.control_calidad import evaluar, nombres_de_pruebas, rechazo_seguro
from nucleo.ejecutor import ejecutar as ejecutar_pruebas
from nucleo.mutador import medir_mutacion
from nucleo.solicitudes import es_libre

CON_CONTROLES = "con_controles"
SIN_CONTROLES = "sin_controles"
MODOS = (CON_CONTROLES, SIN_CONTROLES)
CARPETA_OCULTAS = Path(__file__).resolve().parents[1] / "pruebas_ocultas"
LIMITE_SALIDA = 10_000  # caracteres de la salida de las pruebas que se guardan (los últimos)


def _ahora():
    return datetime.now().isoformat(timespec="seconds")


def _sin_avance(_texto):
    pass


def _medir_con_controles(especificacion, codigo, pruebas, avisar):
    """Pruebas, mutación, revisor y control de calidad, con los atajos de rechazo seguro (RN-05)."""
    modulo = especificacion["modulo"]
    avisar("Ejecutando las pruebas y midiendo la cobertura…")
    mediciones = ejecutar_pruebas(codigo, pruebas, modulo)
    datos = {campo: mediciones[campo] for campo in ("pruebas_total", "pruebas_fallidas", "cobertura")}
    datos["salida_pruebas"] = mediciones["salida"][-LIMITE_SALIDA:]

    if not rechazo_seguro(mediciones):
        avisar("Preparando las pruebas de mutación…")
        mutacion = medir_mutacion(codigo, pruebas, modulo, al_avanzar=avisar)
        mediciones.update({campo: mutacion[campo] for campo in ("mutantes_total", "mutantes_detectados", "mutacion")})
        datos.update({campo: mutacion[campo] for campo in ("mutantes_total", "mutantes_detectados", "mutacion")})
        datos["mutantes_sobrevivientes"] = mutacion["sobrevivientes"]

    revision, llamadas = None, 0
    if not rechazo_seguro(mediciones):
        avisar("Revisor: evaluando el código y las pruebas…")
        para_revisor = {clave: valor for clave, valor in mediciones.items() if clave != "salida"}
        para_revisor["mutantes_sobrevivientes"] = datos.get("mutantes_sobrevivientes", [])
        revision, llamadas = revisar(especificacion, codigo, pruebas, para_revisor)

    avisar("Control de calidad: aplicando las reglas…")
    evaluacion = evaluar(especificacion, pruebas, mediciones, revision)
    datos.update(respuesta_revisor=revision, veredicto=evaluacion["veredicto"], reglas_evaluadas=evaluacion["reglas"])
    return datos, llamadas


def _correr_ocultas(especificacion, codigo):
    """Pruebas ocultas sobre el código generado (RN-08). Devuelve (total, fallidas) o (None, None)."""
    archivo = CARPETA_OCULTAS / especificacion["id"] / "test_ocultas.py"
    if not archivo.is_file():
        return None, None
    texto = archivo.read_text(encoding="utf-8")
    resultado = ejecutar_pruebas(codigo, texto, especificacion["modulo"], con_cobertura=False)
    if resultado["error"]:
        # Si el código no carga o se cuelga, todas cuentan como fallidas.
        total = len(nombres_de_pruebas(texto))
        return total, total
    return resultado["pruebas_total"], resultado["pruebas_fallidas"]


def ejecutar(especificacion_id, modo, al_avanzar=None):
    """Recorre el flujo, guarda la ejecución y la devuelve como obtener_ejecucion."""
    if modo not in MODOS:
        raise ValueError(f"Modo desconocido: {modo}")
    avisar = al_avanzar or _sin_avance
    inicio = time.monotonic()
    datos = {"especificacion_id": especificacion_id, "modo": modo, "modelo": MODELO, "fecha": _ahora()}

    avisar("Obteniendo la especificación del servidor MCP…")
    especificacion = obtener_especificacion(especificacion_id)  # si falla, no se guarda nada
    datos["especificacion"] = especificacion  # copia de lo que se pidió (data-model.md)

    llamadas = 0
    try:
        avisar("Planificador: preparando el plan…")
        llamadas += 1
        datos["plan"] = planificar(especificacion)
        avisar("Implementador: escribiendo el código y las pruebas…")
        llamadas += 1
        generado = implementar(especificacion, datos["plan"])
    except ErrorClienteIA as error:
        # RN-10: sin veredicto ni pruebas ocultas.
        datos.update(estado="error", motivo_error=str(error), llamadas_modelo=llamadas,
                     duracion_segundos=round(time.monotonic() - inicio, 1))
        avisar("La ejecución terminó con error.")
        return base_datos.obtener_ejecucion(base_datos.guardar_ejecucion(datos))

    datos.update(estado="completada", codigo=generado["codigo"], pruebas=generado["pruebas"])
    if modo == CON_CONTROLES:
        medidos, llamadas_revisor = _medir_con_controles(especificacion, generado["codigo"], generado["pruebas"], avisar)
        datos.update(medidos)
        llamadas += llamadas_revisor
    else:
        datos["veredicto"] = "aceptado"  # sin controles se acepta tal cual (RN-08)
    datos.update(llamadas_modelo=llamadas, duracion_segundos=round(time.monotonic() - inicio, 1))

    if es_libre(especificacion_id):
        avisar("Pruebas ocultas: no aplican a una petición libre, que queda fuera de la comparación.")
    else:
        avisar("Pruebas ocultas: midiendo el resultado para la comparación…")
    datos["ocultas_total"], datos["ocultas_fallidas"] = _correr_ocultas(especificacion, generado["codigo"])

    avisar("Guardando la ejecución…")
    return base_datos.obtener_ejecucion(base_datos.guardar_ejecucion(datos))


def registrar_decision(ejecucion_id, decision, quien, comentario=None):
    """Guarda la decisión humana (RN-07) y devuelve la ejecución actualizada."""
    base_datos.registrar_decision(ejecucion_id, decision, quien, _ahora(), comentario)
    return base_datos.obtener_ejecucion(ejecucion_id)


def _resumen(ejecucion):
    lineas = [
        f"Ejecución {ejecucion['id']} ({ejecucion['modo']}): {ejecucion['estado']}",
        f"Duración: {ejecucion['duracion_segundos']} s · llamadas al modelo: {ejecucion['llamadas_modelo']}",
    ]
    if ejecucion["estado"] == "error":
        lineas.append(f"Motivo: {ejecucion['motivo_error']}")
        return "\n".join(lineas)
    lineas.append(f"Veredicto: {ejecucion['veredicto']}")
    if ejecucion["modo"] == CON_CONTROLES:
        mutacion = "no medida" if ejecucion["mutacion"] is None else f"{ejecucion['mutacion']} %"
        lineas.append(
            f"Pruebas: {ejecucion['pruebas_fallidas']} fallidas de {ejecucion['pruebas_total']} · "
            f"cobertura: {ejecucion['cobertura']} % · mutación: {mutacion}"
        )
        for sobreviviente in ejecucion["mutantes_sobrevivientes"] or []:
            lineas.append(f"  Mutante sobreviviente: {sobreviviente}")
        for regla in ejecucion["reglas_evaluadas"]:
            if regla["resultado"] == "no_cumple":
                lineas.append(f"  {regla['regla']}: {regla['detalle']}")
    if ejecucion["ocultas_total"] is not None:
        lineas.append(f"Pruebas ocultas: {ejecucion['ocultas_fallidas']} fallidas de {ejecucion['ocultas_total']}")
    return "\n".join(lineas)


def main(argumentos=None):
    sys.stdout.reconfigure(errors="replace")  # la consola de Windows no muestra todos los caracteres
    lector = argparse.ArgumentParser(description="Ejecuta el flujo para una especificación del catálogo.")
    lector.add_argument("especificacion_id")
    lector.add_argument("--sin-controles", action="store_true")
    opciones = lector.parse_args(argumentos)
    modo = SIN_CONTROLES if opciones.sin_controles else CON_CONTROLES
    ejecucion = ejecutar(opciones.especificacion_id, modo, al_avanzar=print)
    print()
    print(_resumen(ejecucion))


if __name__ == "__main__":
    main()

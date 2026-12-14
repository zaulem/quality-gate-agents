"""Control de calidad determinista (business-rules.md RN-03 a RN-05).

Recibe las mediciones del ejecutor y la evaluación del revisor, evalúa las
reglas RN-05 en orden y devuelve el veredicto con la lista de reglas.
No llama a la IA ni ejecuta código: con los mismos datos, el mismo resultado.
"""
import ast

# Umbrales iniciales (RN-04). Se calibran aquí y cada ajuste se registra en business-rules.md.
COBERTURA_RECHAZO = 70.0
COBERTURA_ACEPTACION = 85.0
MUTACION_RECHAZO = 50.0
MUTACION_ACEPTACION = 70.0

CUMPLE = "cumple"
NO_CUMPLE = "no_cumple"
NO_APLICA = "no_aplica"

ACEPTADO = "aceptado"
RECHAZADO = "rechazado"
REVISION_HUMANA = "revision_humana"

# Reglas de RN-05 que llevan a rechazo (1 a 5); las demás (6 a 11) llevan a revisión humana.
REGLAS_DE_RECHAZO = {f"RN-05.{numero}" for numero in range(1, 6)}


def nombres_de_pruebas(pruebas):
    """Devuelve los nombres de las funciones test_* del texto de pruebas, sin ejecutarlo."""
    try:
        arbol = ast.parse(pruebas)
    except SyntaxError:
        return set()
    return {
        nodo.name
        for nodo in ast.walk(arbol)
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)) and nodo.name.startswith("test_")
    }


def criterios_sin_prueba(criterios, pruebas):
    """Ids de criterios sin una prueba cuyo nombre empiece por test_<id>_ (RN-03)."""
    nombres = nombres_de_pruebas(pruebas)
    sin_prueba = []
    for criterio in criterios:
        prefijo = f"test_{criterio['id'].lower()}_"
        if not any(nombre.startswith(prefijo) for nombre in nombres):
            sin_prueba.append(criterio["id"])
    return sin_prueba


def _regla(numero, resultado, detalle):
    return {"regla": f"RN-05.{numero}", "resultado": resultado, "detalle": detalle}


def _reglas_de_rechazo(mediciones):
    """Condiciones 1 a 5 de RN-05: solo usan mediciones."""
    error = mediciones.get("error")
    total = mediciones.get("pruebas_total")
    fallidas = mediciones.get("pruebas_fallidas")
    cobertura = mediciones.get("cobertura")
    mutacion = mediciones.get("mutacion")
    reglas = []

    # Rechazo
    reglas.append(_regla(1, NO_CUMPLE if error == "carga" else CUMPLE,
                         "El código no se pudo cargar" if error == "carga" else "El código carga"))
    reglas.append(_regla(2, NO_CUMPLE if error == "tiempo" else CUMPLE,
                         "Se excedió el tiempo límite" if error == "tiempo" else "Dentro del tiempo límite"))

    if error:
        reglas.append(_regla(3, NO_APLICA, "No se ejecutaron las pruebas"))
    elif not total:
        reglas.append(_regla(3, NO_CUMPLE, "No hay pruebas"))
    elif fallidas:
        reglas.append(_regla(3, NO_CUMPLE, f"{fallidas} de {total} pruebas fallaron"))
    else:
        reglas.append(_regla(3, CUMPLE, f"{total} pruebas pasaron"))

    if error or cobertura is None:
        reglas.append(_regla(4, NO_APLICA, "Cobertura no medida"))
    else:
        reglas.append(_regla(4, NO_CUMPLE if cobertura < COBERTURA_RECHAZO else CUMPLE,
                             f"Cobertura {cobertura:.1f}% (mínimo {COBERTURA_RECHAZO:.0f}%)"))

    if error or (mutacion is None and _hay_rechazo(reglas)):
        reglas.append(_regla(5, NO_APLICA, "La mutación no se midió: ya hay rechazo"))
    elif mutacion is None:
        reglas.append(_regla(5, NO_APLICA, "Mutación no medible"))
    else:
        reglas.append(_regla(5, NO_CUMPLE if mutacion < MUTACION_RECHAZO else CUMPLE,
                             f"Mutación {mutacion:.1f}% (mínimo {MUTACION_RECHAZO:.0f}%)"))
    return reglas


def _hay_rechazo(reglas):
    return any(regla["resultado"] == NO_CUMPLE for regla in reglas)


def rechazo_seguro(mediciones):
    """True si ya aplica una condición de rechazo (1 a 5): nada posterior cambia el veredicto."""
    return _hay_rechazo(_reglas_de_rechazo(mediciones))


def _evaluar_reglas(especificacion, pruebas, mediciones, revision):
    error = mediciones.get("error")
    cobertura = mediciones.get("cobertura")
    mutacion = mediciones.get("mutacion")
    reglas = _reglas_de_rechazo(mediciones)
    # Rechazo seguro antes de la mutación (1 a 4) y antes del revisor (1 a 5).
    rechazo_previo_a_mutacion = _hay_rechazo(reglas[:4])
    rechazo_previo_a_revisor = _hay_rechazo(reglas)

    # Revisión humana
    if error or cobertura is None or cobertura < COBERTURA_RECHAZO:
        reglas.append(_regla(6, NO_APLICA, "La cobertura no está en la zona gris"))
    else:
        en_gris = cobertura < COBERTURA_ACEPTACION
        reglas.append(_regla(6, NO_CUMPLE if en_gris else CUMPLE,
                             f"Cobertura {cobertura:.1f}% (aceptación desde {COBERTURA_ACEPTACION:.0f}%)"))

    if error or mutacion is None or mutacion < MUTACION_RECHAZO:
        reglas.append(_regla(7, NO_APLICA, "La mutación no está en la zona gris"))
    else:
        en_gris = mutacion < MUTACION_ACEPTACION
        reglas.append(_regla(7, NO_CUMPLE if en_gris else CUMPLE,
                             f"Mutación {mutacion:.1f}% (aceptación desde {MUTACION_ACEPTACION:.0f}%)"))

    sin_prueba = criterios_sin_prueba(especificacion["criterios"], pruebas)
    if sin_prueba:
        reglas.append(_regla(8, NO_CUMPLE, "Criterios sin prueba: " + ", ".join(sin_prueba)))
    else:
        reglas.append(_regla(8, CUMPLE, "Todos los criterios tienen prueba"))

    if revision is None and rechazo_previo_a_revisor:
        reglas.append(_regla(9, NO_APLICA, "No se consultó al revisor: ya hay rechazo"))
        reglas.append(_regla(10, NO_APLICA, "No se consultó al revisor: ya hay rechazo"))
    elif revision is None:
        reglas.append(_regla(9, NO_APLICA, "Sin evaluación válida del revisor"))
        reglas.append(_regla(10, NO_CUMPLE, "El revisor no entregó una respuesta válida"))
    else:
        opinion = revision["veredicto_revisor"]
        reglas.append(_regla(9, CUMPLE if opinion == "cumple" else NO_CUMPLE, f"El revisor dice: {opinion}"))
        reglas.append(_regla(10, CUMPLE, "Respuesta del revisor válida"))

    if error:
        reglas.append(_regla(11, NO_APLICA, "No se ejecutaron las pruebas"))
    elif mutacion is None and rechazo_previo_a_mutacion:
        reglas.append(_regla(11, NO_APLICA, "La mutación no se midió: ya hay rechazo"))
    elif mutacion is None:
        reglas.append(_regla(11, NO_CUMPLE, "Las pruebas pasan, pero no se pudo comprobar que detecten errores: "
                                "el código no tiene operadores (<, ==, +, and…) que alterar"))
    else:
        reglas.append(_regla(11, CUMPLE, "Mutación medida"))

    return reglas


def evaluar(especificacion, pruebas, mediciones, revision):
    """Aplica RN-05 y devuelve {"veredicto": ..., "reglas": [...]}.

    revision es la respuesta validada del revisor, o None si no dio una válida
    después del reintento (RN-06) o si no se le consultó por un rechazo seguro.
    """
    reglas = _evaluar_reglas(especificacion, pruebas, mediciones, revision)
    fallidas = {regla["regla"] for regla in reglas if regla["resultado"] == NO_CUMPLE}
    if fallidas & REGLAS_DE_RECHAZO:
        veredicto = RECHAZADO
    elif fallidas:
        veredicto = REVISION_HUMANA
    else:
        veredicto = ACEPTADO
    return {"veredicto": veredicto, "reglas": reglas}

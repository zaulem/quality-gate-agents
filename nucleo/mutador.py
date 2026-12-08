"""Pruebas de mutación con un mutador propio (architecture.md D5, RN-03).

Crea mutantes del código generado cambiando un operador a la vez y ejecuta las
pruebas del implementador contra cada uno. Un mutante es detectado si alguna
prueba falla, si se agota el tiempo o si no carga.
"""
import ast

from nucleo.ejecutor import ejecutar

TIEMPO_LIMITE_MUTANTE = 10  # segundos; un mutante puede crear un ciclo infinito

# Tabla de D5: operador original -> operador mutado
_COMPARACIONES = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt,
    ast.Gt: ast.GtE, ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
}
_ARITMETICOS = {ast.Add: ast.Sub, ast.Sub: ast.Add}
_LOGICOS = {ast.And: ast.Or, ast.Or: ast.And}

_SIMBOLOS = {
    ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!=",
    ast.Add: "+", ast.Sub: "-", ast.And: "and", ast.Or: "or",
}


def _sitios(arbol):
    """Lugares mutables en orden de aparición: (línea, columna, nodo, índice del operador)."""
    sitios = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Compare):
            for indice, operador in enumerate(nodo.ops):
                if type(operador) in _COMPARACIONES:
                    sitios.append((nodo.lineno, nodo.col_offset, indice, nodo))
        elif isinstance(nodo, ast.BinOp) and type(nodo.op) in _ARITMETICOS:
            sitios.append((nodo.lineno, nodo.col_offset, 0, nodo))
        elif isinstance(nodo, ast.BoolOp) and type(nodo.op) in _LOGICOS:
            sitios.append((nodo.lineno, nodo.col_offset, 0, nodo))
        elif isinstance(nodo, ast.Constant) and isinstance(nodo.value, bool):
            sitios.append((nodo.lineno, nodo.col_offset, 0, nodo))
    sitios.sort(key=lambda sitio: sitio[:3])
    return sitios


def _mutar(nodo, indice):
    """Cambia el operador del sitio y devuelve (original, mutación) como texto."""
    if isinstance(nodo, ast.Compare):
        original = type(nodo.ops[indice])
        nodo.ops[indice] = _COMPARACIONES[original]()
        return _SIMBOLOS[original], _SIMBOLOS[type(nodo.ops[indice])]
    if isinstance(nodo, ast.BinOp):
        original = type(nodo.op)
        nodo.op = _ARITMETICOS[original]()
        return _SIMBOLOS[original], _SIMBOLOS[type(nodo.op)]
    if isinstance(nodo, ast.BoolOp):
        original = type(nodo.op)
        nodo.op = _LOGICOS[original]()
        return _SIMBOLOS[original], _SIMBOLOS[type(nodo.op)]
    original = nodo.value
    nodo.value = not original
    return str(original), str(nodo.value)


def generar_mutantes(codigo):
    """Devuelve la lista de mutantes: {"descripcion", "codigo"}, uno por operador de la tabla D5."""
    try:
        cantidad = len(_sitios(ast.parse(codigo)))
    except SyntaxError:
        return []
    mutantes = []
    for numero in range(cantidad):
        arbol = ast.parse(codigo)  # árbol nuevo: cada mutante cambia un solo operador
        linea, _, indice, nodo = _sitios(arbol)[numero]
        original, mutacion = _mutar(nodo, indice)
        mutantes.append({
            "descripcion": f"línea {linea}: {original} → {mutacion}",
            "codigo": ast.unparse(arbol),
        })
    return mutantes


def medir_mutacion(codigo, pruebas, modulo, al_avanzar=None,
                   tiempo_limite=TIEMPO_LIMITE_MUTANTE, carpeta_base=None):
    """Ejecuta las pruebas contra cada mutante y devuelve el puntaje de mutación.

    al_avanzar, si se indica, recibe un texto después de cada mutante para
    mostrar el progreso. Con 0 mutantes la mutación es nula (RN-03).
    """
    mutantes = generar_mutantes(codigo)
    detectados = 0
    sobrevivientes = []
    for numero, mutante in enumerate(mutantes, start=1):
        resultado = ejecutar(mutante["codigo"], pruebas, modulo, tiempo_limite=tiempo_limite,
                             carpeta_base=carpeta_base, con_cobertura=False)
        if resultado["error"] or resultado["pruebas_fallidas"]:
            detectados += 1
        else:
            sobrevivientes.append(mutante["descripcion"])
        if al_avanzar:
            al_avanzar(f"Pruebas de mutación: {numero} de {len(mutantes)}")

    total = len(mutantes)
    return {
        "mutantes_total": total,
        "mutantes_detectados": detectados,
        "mutacion": round(detectados / total * 100, 1) if total else None,
        "sobrevivientes": sobrevivientes,
    }

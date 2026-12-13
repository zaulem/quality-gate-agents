"""Peticiones libres: validar y guardar la especificación que aprueba la persona (RN-11, api.md §9).

Sin IA. Lo que escribe la persona es texto: nunca se usa para armar rutas de
archivo. El identificador y el módulo se derivan de un número consecutivo.
"""
import ast
import json
import keyword
import re
from pathlib import Path

CARPETA_SOLICITUDES = Path(__file__).resolve().parents[1] / "solicitudes"
PREFIJO = "libre-"
PATRON_ID = re.compile(r"^libre-(\d{3,})$")
RESTRICCIONES = ["Solo biblioteca estándar de Python"]

# Largos permitidos (RN-11): (mínimo, máximo) en caracteres.
LARGO_NOMBRE = (3, 80)
LARGO_FIRMA = 200
LARGO_DESCRIPCION = (10, 1000)
LARGO_REGLA = (5, 400)
MAXIMO_REGLAS = 15


def es_libre(especificacion_id):
    return str(especificacion_id).startswith(PREFIJO)


def _largo(texto, minimo, maximo, campo, errores):
    largo = len(texto)
    if largo < minimo or largo > maximo:
        errores.append(f"{campo}: debe tener entre {minimo} y {maximo} caracteres (tiene {largo}).")


def _validar_firma(firma, errores):
    if not firma:
        errores.append("Firma: escribe la firma de la función, por ejemplo calcular_envio(peso_kg: float) -> float.")
        return
    if "\n" in firma or "\r" in firma:
        errores.append("Firma: debe ir en una sola línea.")
        return
    if len(firma) > LARGO_FIRMA:
        errores.append(f"Firma: debe tener hasta {LARGO_FIRMA} caracteres.")
        return
    try:
        arbol = ast.parse(f"def {firma}:\n    pass\n")
    except SyntaxError:
        errores.append("Firma: no es la firma de una función de Python. "
                       "Ejemplo: calcular_envio(peso_kg: float) -> float")
        return
    if len(arbol.body) != 1 or not isinstance(arbol.body[0], ast.FunctionDef):
        errores.append("Firma: debe describir una sola función.")
        return
    nombre = arbol.body[0].name
    if keyword.iskeyword(nombre) or nombre.startswith("_"):
        errores.append(f"Firma: «{nombre}» no sirve como nombre de función.")


def validar(borrador):
    """Devuelve la lista de errores del borrador (vacía si es válido)."""
    errores = []
    _largo(borrador.get("nombre", "").strip(), *LARGO_NOMBRE, "Nombre", errores)
    _validar_firma(borrador.get("firma", "").strip(), errores)
    _largo(borrador.get("descripcion", "").strip(), *LARGO_DESCRIPCION, "Descripción", errores)
    reglas = [r.strip() for r in borrador.get("reglas", [])]
    if not reglas:
        errores.append("Reglas: incluye al menos una; con ellas se decide qué es correcto.")
    elif len(reglas) > MAXIMO_REGLAS:
        errores.append(f"Reglas: incluye hasta {MAXIMO_REGLAS}.")
    for numero, regla in enumerate(reglas, start=1):
        _largo(regla, *LARGO_REGLA, f"Regla {numero}", errores)
    return errores


def _siguiente_numero(carpeta):
    numeros = [int(m.group(1)) for a in carpeta.glob("libre-*.json") if (m := PATRON_ID.match(a.stem))]
    return max(numeros, default=0) + 1


def guardar(borrador, carpeta=None):
    """Guarda el borrador como especificación libre y la devuelve. Lanza ValueError si no es válido."""
    errores = validar(borrador)
    if errores:
        raise ValueError(" ".join(errores))
    carpeta = Path(carpeta or CARPETA_SOLICITUDES)
    carpeta.mkdir(parents=True, exist_ok=True)
    numero = _siguiente_numero(carpeta)
    while True:
        identificador = f"{PREFIJO}{numero:03d}"
        especificacion = {
            "id": identificador,
            "nombre": borrador["nombre"].strip(),
            "modulo": f"libre_{numero:03d}.py",
            "firma": borrador["firma"].strip(),
            "descripcion": borrador["descripcion"].strip(),
            "criterios": [{"id": f"AC{i:02d}", "descripcion": regla.strip()}
                          for i, regla in enumerate(borrador["reglas"], start=1)],
            "ejemplos": [],
            "restricciones": RESTRICCIONES,
        }
        try:
            # "x" no sobrescribe: si otro guardado tomó ese número, se prueba el siguiente.
            with open(carpeta / f"{identificador}.json", "x", encoding="utf-8") as archivo:
                json.dump(especificacion, archivo, ensure_ascii=False, indent=2)
            return especificacion
        except FileExistsError:
            numero += 1

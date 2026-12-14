"""Peticiones libres: validar y guardar la especificación que aprueba la persona (RN-11, api.md §9).

Sin IA. El identificador y el módulo se derivan del nombre de la función de la
firma (ya validada con ast), reducido a [a-z0-9_], más un número consecutivo:
es-mayor-de-edad-005-libre y es_mayor_de_edad_005.py.
"""
import ast
import json
import keyword
import re
import unicodedata
from pathlib import Path

CARPETA_SOLICITUDES = Path(__file__).resolve().parents[1] / "solicitudes"
PREFIJO = "libre-"   # formato anterior: libre-001
SUFIJO = "-libre"    # formato actual: <funcion>-005-libre
# El número de ambos formatos; la numeración es una sola para los dos.
PATRON_NUMERO = re.compile(r"^(?:libre-(\d{3,})|[a-z0-9-]+-(\d{3,})-libre)$")
LARGO_BASE = 40
RESTRICCIONES = ["Solo biblioteca estándar de Python"]

# Largos permitidos (RN-11): (mínimo, máximo) en caracteres.
LARGO_NOMBRE = (3, 80)
LARGO_FIRMA = 200
LARGO_DESCRIPCION = (10, 1000)
LARGO_REGLA = (5, 400)
MAXIMO_REGLAS = 15


def es_libre(especificacion_id):
    texto = str(especificacion_id)
    return texto.startswith(PREFIJO) or texto.endswith(SUFIJO)


def base_del_nombre(firma):
    """Nombre de la función de la firma, sin tildes y solo con [a-z0-9_]. Ejemplo: año → ano."""
    nombre = ast.parse(f"def {firma}:\n    pass\n").body[0].name
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    base = re.sub(r"[^a-z0-9_]", "", sin_tildes.lower())
    base = re.sub(r"_+", "_", base).strip("_")[:LARGO_BASE].strip("_")
    if not base:
        return "funcion"
    # El sandbox trata los archivos test_*.py como pruebas: el módulo no puede empezar así.
    return f"funcion_{base}" if base[0].isdigit() or base.startswith("test") else base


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
    numeros = [int(m.group(1) or m.group(2)) for a in carpeta.glob("*.json")
               if (m := PATRON_NUMERO.match(a.stem))]
    return max(numeros, default=0) + 1


def guardar(borrador, carpeta=None):
    """Guarda el borrador como especificación libre y la devuelve. Lanza ValueError si no es válido."""
    errores = validar(borrador)
    if errores:
        raise ValueError(" ".join(errores))
    carpeta = Path(carpeta or CARPETA_SOLICITUDES)
    carpeta.mkdir(parents=True, exist_ok=True)
    base = base_del_nombre(borrador["firma"].strip())
    numero = _siguiente_numero(carpeta)
    while True:
        identificador = f"{base.replace('_', '-')}-{numero:03d}{SUFIJO}"
        especificacion = {
            "id": identificador,
            "nombre": borrador["nombre"].strip(),
            "modulo": f"{base}_{numero:03d}.py",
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

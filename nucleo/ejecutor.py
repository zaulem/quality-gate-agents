"""Ejecutor de pruebas en el sandbox (api.md §5, architecture.md D2, RN-09).

Escribe el módulo y sus pruebas en una subcarpeta nueva del sandbox, fuera del
repositorio, los ejecuta con un comando fijo bajo coverage y con tiempo límite,
y devuelve las mediciones. La subcarpeta se borra al terminar.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parents[1]
CARPETA_SANDBOX = RAIZ_REPO.parent / "sandbox"
TIEMPO_LIMITE = 30  # segundos
CORREDOR = Path(__file__).resolve().with_name("corredor_pruebas.py")
ARCHIVO_RESULTADO = "resultado_pruebas.json"
ARCHIVO_COBERTURA = "cobertura.json"


def _mediciones(error=None, pruebas_total=None, pruebas_fallidas=None, cobertura=None, salida=""):
    return {
        "error": error,
        "pruebas_total": pruebas_total,
        "pruebas_fallidas": pruebas_fallidas,
        "cobertura": cobertura,
        "mutantes_total": None,
        "mutantes_detectados": None,
        "mutacion": None,
        "salida": salida,
    }


def _entorno():
    """Variables de entorno sin PYTHONPATH, para que no se cuele otro código."""
    return {clave: valor for clave, valor in os.environ.items() if clave != "PYTHONPATH"}


def _correr(comando, carpeta, tiempo_limite):
    return subprocess.run(
        comando,
        cwd=carpeta,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=tiempo_limite,
        env=_entorno(),
    )


def _leer_cobertura(carpeta, tiempo_limite):
    comando = [sys.executable, "-m", "coverage", "json", "-q", "-o", ARCHIVO_COBERTURA]
    _correr(comando, carpeta, tiempo_limite)
    archivo = carpeta / ARCHIVO_COBERTURA
    if not archivo.is_file():
        return None
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    return round(datos["totals"]["percent_covered"], 1)


def medir(carpeta, tiempo_limite=TIEMPO_LIMITE, con_cobertura=True):
    """Ejecuta las pruebas que ya están en la carpeta y devuelve las mediciones.

    Sin cobertura es más rápido; lo usa el mutador, que solo necesita saber si alguna prueba falla.
    """
    if con_cobertura:
        comando = [sys.executable, "-m", "coverage", "run", "--source=.", "--omit=test_*.py", str(CORREDOR)]
    else:
        comando = [sys.executable, str(CORREDOR)]
    try:
        proceso = _correr(comando, carpeta, tiempo_limite)
    except subprocess.TimeoutExpired:
        return _mediciones(error="tiempo", salida=f"Se excedió el tiempo límite de {tiempo_limite} s")

    archivo = carpeta / ARCHIVO_RESULTADO
    if not archivo.is_file():
        return _mediciones(error="carga", salida=(proceso.stdout + proceso.stderr).strip())

    resultado = json.loads(archivo.read_text(encoding="utf-8"))
    if resultado["error"]:
        return _mediciones(error="carga", salida=resultado["detalle"])

    cobertura = None
    if con_cobertura:
        try:
            cobertura = _leer_cobertura(carpeta, tiempo_limite)
        except subprocess.TimeoutExpired:
            pass
    return _mediciones(
        pruebas_total=resultado["pruebas_total"],
        pruebas_fallidas=resultado["pruebas_fallidas"],
        cobertura=cobertura,
        salida=resultado["detalle"],
    )


def crear_carpeta(carpeta_base=None):
    """Crea una subcarpeta nueva en el sandbox; se niega si queda dentro del repositorio."""
    base = Path(carpeta_base) if carpeta_base else CARPETA_SANDBOX
    base = base.resolve()
    if base == RAIZ_REPO or base.is_relative_to(RAIZ_REPO):
        raise ValueError(f"El sandbox debe estar fuera del repositorio: {base}")
    base.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="ejecucion_", dir=base))


def ejecutar(codigo, pruebas, modulo, tiempo_limite=TIEMPO_LIMITE, carpeta_base=None, con_cobertura=True):
    """Escribe el módulo y sus pruebas en el sandbox, los ejecuta y devuelve las mediciones.

    Sirve también para las pruebas ocultas: se pasa su texto en lugar de las
    pruebas del implementador.
    """
    carpeta = crear_carpeta(carpeta_base)
    try:
        (carpeta / modulo).write_text(codigo, encoding="utf-8")
        (carpeta / f"test_{modulo}").write_text(pruebas, encoding="utf-8")
        return medir(carpeta, tiempo_limite, con_cobertura)
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)

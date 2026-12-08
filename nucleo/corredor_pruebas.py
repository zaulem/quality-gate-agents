"""Corredor fijo de pruebas.

El ejecutor lo lanza dentro de la subcarpeta del sandbox (carpeta de trabajo),
bajo coverage. Descubre los archivos test_*.py, los ejecuta con unittest y
escribe el resultado en un JSON, para que lo que imprima el código generado no
confunda la medición.
"""
import json
import sys
import traceback
import unittest
from pathlib import Path

ARCHIVO_RESULTADO = "resultado_pruebas.json"


class ResultadoPorPrueba(unittest.TestResult):
    """Cuenta pruebas fallidas, no casos: varios subTest fallidos cuentan como una."""

    def __init__(self):
        super().__init__()
        self.fallidas = set()
        self.detalles = []

    def _registrar(self, test, err):
        self.fallidas.add(test.id())
        self.detalles.append(f"{test}\n{self._exc_info_to_string(err, test)}")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._registrar(test, err)

    def addError(self, test, err):
        super().addError(test, err)
        self._registrar(test, err)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self._registrar(test, err)


def _aplanar(suite):
    for elemento in suite:
        if isinstance(elemento, unittest.TestSuite):
            yield from _aplanar(elemento)
        else:
            yield elemento


def main():
    carpeta = Path.cwd()
    sys.path.insert(0, str(carpeta))
    cargador = unittest.TestLoader()
    suite = cargador.discover(str(carpeta), pattern="test_*.py", top_level_dir=str(carpeta))

    if cargador.errors:
        resultado = {"error": "carga", "detalle": "\n".join(cargador.errors)}
    else:
        casos = list(_aplanar(suite))
        registro = ResultadoPorPrueba()
        try:
            suite.run(registro)
        except BaseException:  # el código generado podría llamar a sys.exit()
            registro.detalles.append(traceback.format_exc())
        resultado = {
            "error": None,
            "pruebas_total": len(casos),
            "pruebas_fallidas": len(registro.fallidas),
            "detalle": "\n".join(registro.detalles),
        }

    (carpeta / ARCHIVO_RESULTADO).write_text(json.dumps(resultado, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

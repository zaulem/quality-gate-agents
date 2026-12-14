"""Verifica que existan los documentos obligatorios del proyecto."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

# Se amplía cada vez que se agrega una spec obligatoria (architecture, acceptance-criteria, etc.)
DOCUMENTOS_OBLIGATORIOS = [
    "README.md",
    "CLAUDE.md",
    "AI-LOG.md",
    "CHANGELOG.md",
    "specs/outcome.md",
    "specs/architecture.md",
    "specs/business-rules.md",
    "specs/api.md",
    "specs/data-model.md",
    "specs/acceptance-criteria.md",
    "specs/ai-log.md",
]


class TestEstructura(unittest.TestCase):
    def test_documentos_obligatorios_existen(self):
        for ruta in DOCUMENTOS_OBLIGATORIOS:
            with self.subTest(ruta=ruta):
                self.assertTrue((RAIZ / ruta).is_file(), f"Falta {ruta}")


if __name__ == "__main__":
    unittest.main()

"""Carga los skills (criterios en Markdown) que usan los agentes."""
from pathlib import Path

CARPETA_SKILLS = Path(__file__).resolve().parents[1] / "skills"


def cargar_skill(nombre):
    """Devuelve el texto de skills/<nombre>.md."""
    return (CARPETA_SKILLS / f"{nombre}.md").read_text(encoding="utf-8")

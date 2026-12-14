"""Entrada de la interfaz: streamlit run app/principal.py

Banda con el título y el switch de tema, y debajo el submenú con las páginas
(architecture.md D6). Cada página vive en app/paginas/.
"""
import sys
from pathlib import Path

# streamlit run agrega la carpeta app/ a la ruta de Python, no la raíz del repositorio.
RAIZ_REPO = Path(__file__).resolve().parents[1]
if str(RAIZ_REPO) not in sys.path:
    sys.path.insert(0, str(RAIZ_REPO))

import streamlit as st  # noqa: E402

from app.estilos import aplicar_estilos, encabezado  # noqa: E402

CARPETA_PAGINAS = Path(__file__).resolve().with_name("paginas")
DESCRIPCION = ("Genera funciones en Python con tres agentes de IA y comprueba su calidad "
               "antes de aceptarlas. Los casos que el control no puede decidir pasan a revisión humana.")

st.set_page_config(page_title="Quality Gate Agents", page_icon="🛡️", layout="wide")
paginas = [
    st.Page(CARPETA_PAGINAS / "generar.py", title="Generar", icon=":material/auto_awesome:", default=True),
    st.Page(CARPETA_PAGINAS / "experimento.py", title="Experimento", icon=":material/science:"),
    st.Page(CARPETA_PAGINAS / "historial.py", title="Historial", icon=":material/history:"),
    st.Page(CARPETA_PAGINAS / "comparacion.py", title="Comparación", icon=":material/compare_arrows:"),
]
pagina = st.navigation(paginas, position="hidden")

aplicar_estilos()
encabezado("Quality Gate Agents", DESCRIPCION)
with st.container(horizontal=True, key="qg_submenu"):
    for destino in paginas:
        st.page_link(destino)
pagina.run()

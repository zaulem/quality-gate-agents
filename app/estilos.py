"""Estilos propios de la interfaz (architecture.md D6).

Solo el encabezado y las insignias del veredicto. Los colores salen de las
variables del tema de Streamlit cuando existen, así se ven bien en claro y en oscuro.
"""
import html

import streamlit as st

CSS = """
<style>
.qg-encabezado {
    padding: 1.1rem 1.4rem;
    border-radius: 0.9rem;
    background: linear-gradient(120deg, #0B3D2E 0%, #15805A 70%, #1FA971 100%);
    color: #FFFFFF;
    margin-bottom: 1.2rem;
}
.qg-encabezado h1 { color: #FFFFFF; font-size: 1.7rem; margin: 0; padding: 0; }
.qg-encabezado p { color: #E3F5EC; margin: 0.3rem 0 0 0; }
.qg-insignia {
    display: inline-block;
    padding: 0.35rem 0.9rem;
    border-radius: 999px;
    font-weight: 700;
    letter-spacing: 0.03em;
}
.qg-aceptado { background: #15805A; color: #FFFFFF; }
.qg-rechazado { background: #C0392B; color: #FFFFFF; }
.qg-revision_humana { background: #F5B82E; color: #0B3D2E; }
.qg-error, .qg-sin_veredicto { background: #6B7C76; color: #FFFFFF; }
.qg-encabezado { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
.qg-tema { display: flex; gap: 0.3rem; flex-shrink: 0; }
.qg-tema button {
    border: 1px solid rgba(255, 255, 255, 0.6);
    background: transparent;
    color: #FFFFFF;
    border-radius: 999px;
    padding: 0.2rem 0.75rem;
    font-size: 0.85rem;
    cursor: pointer;
}
.qg-tema button[aria-pressed="true"] { background: #FFFFFF; border-color: #FFFFFF; color: #0B3D2E; font-weight: 700; }
</style>
"""

# Botón de tema (architecture.md D6). Python no puede cambiar el tema, así que el
# botón escribe en el navegador la misma preferencia que guarda el menú de
# Streamlit y recarga la página. Depende del nombre interno de esa preferencia
# en Streamlit 1.68 (stActiveTheme-<ruta>-v2); si cambia, queda el menú nativo.
SELECTOR_TEMA = """
<div class="qg-tema" role="group" aria-label="Tema de la página">
  <button type="button" data-tema="System" title="Según el sistema">🖥 Automático</button>
  <button type="button" data-tema="Light">☀ Claro</button>
  <button type="button" data-tema="Dark">☾ Oscuro</button>
</div>
<script>
(function () {
  const RUTAS = ["/", "/historial", "/comparacion"];
  const clave = (ruta) => "stActiveTheme-" + ruta + "-v2";
  let actual = "System";
  try { actual = JSON.parse(localStorage.getItem(clave(window.location.pathname))) || "System"; } catch (e) {}
  document.querySelectorAll(".qg-tema button").forEach((boton) => {
    boton.setAttribute("aria-pressed", String(boton.dataset.tema === actual));
    boton.onclick = () => {
      new Set([...RUTAS, window.location.pathname]).forEach((ruta) =>
        localStorage.setItem(clave(ruta), JSON.stringify(boton.dataset.tema)));
      window.location.reload();
    };
  });
})();
</script>
"""

INSIGNIAS = {
    "aceptado": "✔ ACEPTADO",
    "rechazado": "✖ RECHAZADO",
    "revision_humana": "⚠ REVISIÓN HUMANA",
    "error": "● ERROR",
}


def aplicar_estilos():
    st.html(CSS)


def encabezado(titulo, subtitulo):
    """Banda con el título y, a la derecha, el botón de tema."""
    st.html(
        f'<div class="qg-encabezado"><div><h1>{html.escape(titulo)}</h1>'
        f"<p>{html.escape(subtitulo)}</p></div>{SELECTOR_TEMA}</div>",
        unsafe_allow_javascript=True,
    )


def insignia(ejecucion):
    """Insignia del veredicto; con estado error no hay veredicto (RN-10)."""
    clave = "error" if ejecucion["estado"] == "error" else ejecucion["veredicto"]
    texto = INSIGNIAS.get(clave, "SIN VEREDICTO")
    st.html(f'<span class="qg-insignia qg-{clave or "sin_veredicto"}">{texto}</span>')

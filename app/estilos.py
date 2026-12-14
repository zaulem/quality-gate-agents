"""Estilos propios de la interfaz (architecture.md D6).

Solo la banda del encabezado, el switch de tema, el submenú y las insignias del
veredicto. El resto de la página usa el tema de Streamlit (.streamlit/config.toml).
"""
import html

import streamlit as st

CSS = """
<style>
/* La banda va arriba del todo: se oculta la barra de Streamlit y se reduce el margen superior. */
[data-testid="stHeader"] { display: none; }
[data-testid="stMainBlockContainer"] { padding-top: 1.2rem; }

.qg-encabezado {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
    padding: 1rem 1.4rem;
    border-radius: 0.9rem;
    background: linear-gradient(120deg, #0B3D2E 0%, #15805A 70%, #1FA971 100%);
    color: #FFFFFF;
}
.qg-encabezado h1 { color: #FFFFFF; font-size: 1.6rem; margin: 0; padding: 0; }
.qg-encabezado p { color: #E3F5EC; margin: 0.25rem 0 0 0; }

/* Switch de tema: sol a la izquierda, luna a la derecha y una perilla con el ícono del modo actual. */
.qg-switch {
    position: relative;
    flex-shrink: 0;
    width: 4.2rem;
    height: 2.1rem;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.7);
    background: rgba(255, 255, 255, 0.15);
    cursor: pointer;
    padding: 0;
    font-size: 0.95rem;
}
.qg-switch .qg-sol, .qg-switch .qg-luna { position: absolute; top: 50%; transform: translateY(-50%); }
.qg-switch .qg-sol { left: 0.45rem; }
.qg-switch .qg-luna { right: 0.55rem; color: #FFFFFF; }
.qg-switch .qg-perilla {
    position: absolute;
    top: 0.2rem;
    left: 0.2rem;
    width: 1.65rem;
    height: 1.65rem;
    border-radius: 50%;
    background: #FFFFFF;
    transition: left 0.2s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
}
.qg-switch .qg-perilla::after { content: "☀️"; }
.qg-switch[aria-checked="true"] .qg-perilla { left: 2.3rem; background: #0B3D2E; color: #F5B82E; }
.qg-switch[aria-checked="true"] .qg-perilla::after { content: "☾"; }
.qg-switch:focus-visible { outline: 3px solid #F5B82E; outline-offset: 2px; }

/* Submenú con las páginas, debajo de la banda. */
.st-key-qg_submenu { margin: 0.3rem 0 0.4rem 0; gap: 0.4rem; }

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
</style>
"""

# Switch de tema (architecture.md D6). Python no puede cambiar el tema, así que el
# switch llama a la función con que Streamlit cambia su tema, sin recargar. Es
# interna de Streamlit 1.68: si no se encuentra, se guarda la preferencia en el
# navegador (stActiveTheme-<ruta>-v2) y se recarga la página.
SWITCH_TEMA = """
<button type="button" class="qg-switch" role="switch" aria-checked="false"
        aria-label="Modo oscuro" title="Cambiar entre modo claro y oscuro">
  <span class="qg-sol" aria-hidden="true">☀️</span>
  <span class="qg-luna" aria-hidden="true">☾</span>
  <span class="qg-perilla" aria-hidden="true"></span>
</button>
<script>
(function () {
  const RUTAS = ["/", "/experimento", "/historial", "/comparacion"];
  const clave = (ruta) => "stActiveTheme-" + ruta + "-v2";

  function contextoDelTema() {
    const app = document.querySelector(".stApp");
    if (!app) return null;
    const fibra = Object.keys(app).find((k) => k.startsWith("__reactFiber"));
    let nodo = fibra && app[fibra];
    while (nodo) {
      const valor = nodo.memoizedProps && nodo.memoizedProps.value;
      if (valor && typeof valor.setTheme === "function" && Array.isArray(valor.availableThemes)) return valor;
      nodo = nodo.return;
    }
    return null;
  }

  function esOscuro() {
    const fondo = getComputedStyle(document.querySelector(".stApp")).backgroundColor;
    const [r, g, b] = fondo.match(/\\d+/g).map(Number);
    return 0.299 * r + 0.587 * g + 0.114 * b < 128;
  }

  function pintar() {
    document.querySelectorAll(".qg-switch").forEach((s) => s.setAttribute("aria-checked", String(esOscuro())));
  }

  pintar();
  document.querySelectorAll(".qg-switch").forEach((switchTema) => {
    switchTema.onclick = () => {
      const destino = esOscuro() ? "Light" : "Dark";
      new Set([...RUTAS, window.location.pathname]).forEach((ruta) =>
        localStorage.setItem(clave(ruta), JSON.stringify(destino)));
      const contexto = contextoDelTema();
      const tema = contexto && contexto.availableThemes.find((t) => t.name.endsWith(destino));
      if (tema) {
        contexto.setTheme(tema);
        setTimeout(pintar, 60);
      } else {
        window.location.reload();
      }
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


def encabezado(titulo, descripcion):
    """Banda con el título, la descripción y, a la derecha, el switch de tema."""
    st.html(
        f'<div class="qg-encabezado"><div><h1>{html.escape(titulo)}</h1>'
        f"<p>{html.escape(descripcion)}</p></div>{SWITCH_TEMA}</div>",
        unsafe_allow_javascript=True,
    )


def insignia(ejecucion):
    """Insignia del veredicto; con estado error no hay veredicto (RN-10)."""
    clave = "error" if ejecucion["estado"] == "error" else ejecucion["veredicto"]
    texto = INSIGNIAS.get(clave, "SIN VEREDICTO")
    st.html(f'<span class="qg-insignia qg-{clave or "sin_veredicto"}">{texto}</span>')

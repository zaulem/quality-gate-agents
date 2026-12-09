"""Acceso al catálogo desde la interfaz, con caché.

Streamlit vuelve a correr la página con cada interacción y cada consulta al
servidor MCP abre un proceso; por eso las respuestas se guardan unos minutos.
"""
import streamlit as st

from mcp_server import cliente

MINUTOS_CACHE = 10


@st.cache_data(ttl=MINUTOS_CACHE * 60, show_spinner="Consultando el catálogo…")
def especificaciones():
    """Lista de {id, nombre}."""
    return cliente.listar_especificaciones()


@st.cache_data(ttl=MINUTOS_CACHE * 60, show_spinner="Consultando la especificación…")
def especificacion(id_especificacion):
    return cliente.obtener_especificacion(id_especificacion)

"""
Página principal del dashboard
"""

import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Dashboard MuNRA - HPC",
    layout="wide"
)

# Panel de navegación lateral
pages = [
    st.Page("inicio.py", title="Inicio", default=True),
    st.Page("geometria.py", title="Geometría y Simulación"),
    st.Page("aceptancia.py", title="Aceptancia Geométrica"),
    st.Page("escalamiento.py", title="Análisis de Scaling"),
    st.Page("app.py", title="Resultados Neptali")
]

navigation = st.navigation(pages)
navigation.run()
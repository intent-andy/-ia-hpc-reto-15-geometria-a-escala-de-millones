import streamlit as st

# Configuración global de la página
st.set_page_config(
    page_title="Dashboard MuNRA - HPC",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Definición del panel de navegación lateral agrupado por dominios
pages = {
    "Información General": [
        st.Page("pages/01_inicio.py", title="Inicio y Contexto", default=True),
    ],
    "Resultados y Analítica": [
        st.Page("pages/02_analisis_fisico.py", title="Análisis Físico (Aceptancia)"),
        st.Page("pages/03_rendimiento_hpc.py", title="Rendimiento HPC (Scaling)")
    ]
}

# Ejecución del enrutador de Streamlit
navigation = st.navigation(pages)
navigation.run()
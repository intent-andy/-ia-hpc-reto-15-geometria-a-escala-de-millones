"""
Página de inicio:
Presentación general del proyecto, objetivos, metodología y resumen de resultados.
"""

import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Inicio",
    layout="wide"
)

# Título y descripción
st.title("Geometría a escala de millones: aceptancia del MuNRA por Monte Carlo masivo",  text_alignment="center")
st.header("Simulación, paralelización y scaling en cluster", text_alignment="center", divider=True)

# Descripción del proyecto
st.header("Descripción del Proyecto")
st.write("""
Aquí añadiremos una descripción general del proyecto, incluyendo los objetivos, la metodología utilizada y un resumen de los resultados obtenidos.
""")

# Links
st.header("Repositorio y video de presentación")
st.write("""- [Repositorio del proyecto en GitLab](https://gitmilab.redclara.net/gilns/ia-hpc-reto-15-geometria-a-escala-de-millones/-/tree/27917861b4d1b3781c05e798bcadd37c105e98d6)
- [Video de presentación del proyecto]()
""")

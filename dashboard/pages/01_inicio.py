import streamlit as st

st.title("MuNRA: Geometría a Escala de Millones")
st.subheader("Simulación, paralelización y análisis de escalabilidad en clúster SCALAC", divider="blue")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ### Objetivo del Proyecto
    Esta plataforma de visualización interactiva presenta los resultados del modelado computacional masivo ($\ge 10^9$ muones generados) 
    para la geometría del detector **MuNRA**.
    
    El análisis se estructura en dos fases principales:
    1. **Análisis Físico:** Evaluación de la aceptancia geométrica, cálculo de bandas de confianza estadística y distribución angular de impactos bajo un modelo de irradiancia cósmica proporcional a $\cos^2\theta$.
    2. **Rendimiento HPC:** Auditoría exhaustiva de escalabilidad (*Strong Scaling* y *Weak Scaling*), evaluando la tasa de procesamiento (*throughput*), la aceleración (*speedup*) y la eficiencia paralela de la ejecución mediante *Array Jobs* en el servidor `guane`.
    
    **Nota de navegación:** Utilice el panel lateral izquierdo para transicionar entre los módulos de analítica física y rendimiento computacional.
    """)

with col2:
    st.info("""
    **Autores de la Investigación (Reto 15):**
    * Neptali Stalin Gil Martorelli
    * Cristian Salvador Usca Cargua
    * Andrés Santiago Caña Blanca
    * Jorge Fabricio Gallegos Maldonado
    
    **Supervisión HPC:**
    * Oscar Carrillo
    * Mario Rafael Ruiz V.
    * Jhann Reyes
    """)

st.divider()

st.markdown("""
### Enlaces de Referencia
* [Repositorio Oficial en GitLab](https://gitmilab.redclara.net/gilns/ia-hpc-reto-15-geometria-a-escala-de-millones)
""")
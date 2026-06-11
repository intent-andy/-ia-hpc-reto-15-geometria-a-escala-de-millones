"""
Página de Aceptancia Geométrica.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

# # Configuración de la página
st.set_page_config(
    page_title="Aceptancia Geométrica",
    layout="wide"
)

df_merge_acceptance_two = pd.read_csv("Two detector/results/merged_acceptance.csv")
df_all_angles_two = pd.read_csv("Two detector/results/all_angles.csv")

# Título 
st.title("Resultados de Aceptancia Geométrica", text_alignment="center")

# Tabla de aceptación geométrica
st.subheader("Tabla de Aceptancia Geométrica para MuNRA con dos placas")
st.dataframe(df_merge_acceptance_two)

# Tabla de ángulos de incidencia
st.subheader("Ángulos de Incidencia para MuNRA con dos placas")
# Filtros para las columnas
columnas = st.multiselect(
    "Selecciona las columnas que deseas visualizar:",
    options=df_all_angles_two.columns.tolist(),
    default=df_all_angles_two.columns.tolist()
)
# Filtros para los ángulos
angulos = st.multiselect(
    "Selecciona los ángulos de incidencia que deseas visualizar:",
    options=df_all_angles_two["detector_angle"].unique().tolist(),
    default=df_all_angles_two["detector_angle"].unique().tolist()
)

# Filtros para la cantidad de intentos por ángulo
intentos = st.slider(
    "Selecciona la cantidad de intentos por ángulo que deseas visualizar:",
    min_value=1,
    max_value=100,
    value=10
)

# Aplicar los filtros a la tabla.
df_angulos_filtrados = df_all_angles_two[df_all_angles_two["detector_angle"].isin(angulos)]
df_filtrado = df_angulos_filtrados.groupby("detector_angle").head(intentos)[columnas]

st.dataframe(df_filtrado)

st.divider()

# Gráficas de la sección stats
st.subheader("Gráficas estadísticas de aceptancia y eventos")

col1, col2 = st.columns(2)
with col1:
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    ax1.errorbar(
        df_merge_acceptance_two["angle"],
        df_merge_acceptance_two["acceptance_mean"],
        yerr=df_merge_acceptance_two["acceptance_std"],
        fmt="o-",
        capsize=4,
    )
    ax1.set_xlabel("Detector angle [deg]")
    ax1.set_ylabel("Acceptance")
    ax1.set_title("Acceptance vs detector angle")
    ax1.grid(True)
    st.pyplot(fig1)

with col2:
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    ax2.plot(
        df_merge_acceptance_two["angle"],
        df_merge_acceptance_two["total_coinc"],
        "o-",
    )
    ax2.set_xlabel("Detector angle [deg]")
    ax2.set_ylabel("Total coincidences")
    ax2.set_title("Coincidences vs detector angle")
    ax2.grid(True)
    st.pyplot(fig2)

col3, col4 = st.columns(2)
with col3:
    mask = df_merge_acceptance_two["acceptance_mean"] > 0
    rel_error = (
        100
        * df_merge_acceptance_two.loc[mask, "acceptance_std"]
        / df_merge_acceptance_two.loc[mask, "acceptance_mean"]
    )
    fig3, ax3 = plt.subplots(figsize=(8, 5))
    ax3.plot(
        df_merge_acceptance_two.loc[mask, "angle"],
        rel_error,
        "o-",
    )
    ax3.set_xlabel("Detector angle [deg]")
    ax3.set_ylabel("Relative uncertainty [%]")
    ax3.set_title("Relative uncertainty of acceptance")
    ax3.grid(True)
    st.pyplot(fig3)

with col4:
    fig4, ax4 = plt.subplots(figsize=(8, 5))
    ax4.plot(
        df_merge_acceptance_two["angle"],
        df_merge_acceptance_two["runtime_mean"],
        "o-",
    )
    ax4.set_xlabel("Detector angle [deg]")
    ax4.set_ylabel("Runtime [s]")
    ax4.set_title("Runtime vs detector angle")
    ax4.grid(True)
    st.pyplot(fig4)

st.subheader("Fracciones de eventos por simulación")

coinc_frac = df_all_angles_two["N_coinc"] / df_all_angles_two["N_total"]
top_frac = df_all_angles_two["N_top_only"] / df_all_angles_two["N_total"]
bottom_frac = df_all_angles_two["N_bottom_only"] / df_all_angles_two["N_total"]
miss_frac = df_all_angles_two["N_miss"] / df_all_angles_two["N_total"]

col5, col6 = st.columns(2)
with col5:
    fig5, ax5 = plt.subplots(figsize=(8, 5))
    ax5.scatter(df_all_angles_two["detector_angle"], coinc_frac, alpha=0.4)
    ax5.set_xlabel("Detector angle [deg]")
    ax5.set_ylabel("Coincidence fraction")
    ax5.set_title("Coincidence fraction per simulation")
    ax5.grid(True)
    st.pyplot(fig5)

with col6:
    fig6, ax6 = plt.subplots(figsize=(8, 5))
    ax6.scatter(df_all_angles_two["detector_angle"], top_frac, alpha=0.4)
    ax6.set_xlabel("Detector angle [deg]")
    ax6.set_ylabel("Top-only fraction")
    ax6.set_title("Top-only events")
    ax6.grid(True)
    st.pyplot(fig6)

col7, col8 = st.columns(2)
with col7:
    fig7, ax7 = plt.subplots(figsize=(8, 5))
    ax7.scatter(df_all_angles_two["detector_angle"], bottom_frac, alpha=0.4)
    ax7.set_xlabel("Detector angle [deg]")
    ax7.set_ylabel("Bottom-only fraction")
    ax7.set_title("Bottom-only events")
    ax7.grid(True)
    st.pyplot(fig7)

with col8:
    fig8, ax8 = plt.subplots(figsize=(8, 5))
    ax8.scatter(df_all_angles_two["detector_angle"], miss_frac, alpha=0.4)
    ax8.set_xlabel("Detector angle [deg]")
    ax8.set_ylabel("Miss fraction")
    ax8.set_title("Missed events")
    ax8.grid(True)
    st.pyplot(fig8)

grouped = df_all_angles_two.groupby("detector_angle").mean(numeric_only=True)
fig9, ax9 = plt.subplots(figsize=(10, 6))
ax9.plot(grouped.index, grouped["N_coinc"] / grouped["N_total"], label="Coinc")
ax9.plot(grouped.index, grouped["N_top_only"] / grouped["N_total"], label="Top only")
ax9.plot(grouped.index, grouped["N_bottom_only"] / grouped["N_total"], label="Bottom only")
ax9.plot(grouped.index, grouped["N_miss"] / grouped["N_total"], label="Miss")
ax9.set_xlabel("Detector angle [deg]")
ax9.set_ylabel("Fraction")
ax9.set_title("Event fractions")
ax9.legend()
ax9.grid(True)
st.pyplot(fig9)
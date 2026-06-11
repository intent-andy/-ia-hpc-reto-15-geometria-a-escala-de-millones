"""
Página de Análisis de Scaling.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

# # Configuración de la página
st.set_page_config(
    page_title="Análisis de Scaling",
    layout="wide"
)

df_scaling_two = pd.read_csv("Two detector/scaling/scaling_summary.csv")

# Título 
st.title("Resultados de Análisis de Scaling", text_alignment="center")

# Tabla de análisis de scaling
st.subheader("Tabla de Análisis de Scaling para MuNRA con dos placas")
st.dataframe(df_scaling_two)

st.divider()

st.subheader("Gráficas de scaling")

col1, col2 = st.columns(2)
with col1:
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(
        df_scaling_two["tasks"],
        df_scaling_two["runtime_mean"],
        "o-",
    )
    ax1.set_xlabel("Number of tasks")
    ax1.set_ylabel("Runtime [s]")
    ax1.set_title("Weak scaling")
    ax1.grid(True)
    st.pyplot(fig1)

with col2:
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    ax2.plot(
        df_scaling_two["tasks"],
        df_scaling_two["throughput_total"],
        "o-",
    )
    ax2.set_xlabel("Number of tasks")
    ax2.set_ylabel("Total throughput [muons/s]")
    ax2.set_title("Throughput scaling")
    ax2.grid(True)
    st.pyplot(fig2)

col3, col4 = st.columns(2)
with col3:
    fig3, ax3 = plt.subplots(figsize=(8, 5))
    ax3.plot(
        df_scaling_two["tasks"],
        df_scaling_two["throughput_mean"],
        "o-",
    )
    ax3.set_xlabel("Number of tasks")
    ax3.set_ylabel("Throughput per task [muons/s]")
    ax3.set_title("Per-task throughput")
    ax3.grid(True)
    st.pyplot(fig3)

with col4:
    t1 = df_scaling_two.loc[df_scaling_two["tasks"] == 1, "runtime_mean"].iloc[0]
    speedup = t1 / df_scaling_two["runtime_mean"]

    fig4, ax4 = plt.subplots(figsize=(8, 5))
    ax4.plot(
        df_scaling_two["tasks"],
        speedup,
        "o-",
        label="Measured",
    )
    ax4.plot(
        df_scaling_two["tasks"],
        df_scaling_two["tasks"],
        "--",
        label="Ideal",
    )
    ax4.set_xlabel("Tasks")
    ax4.set_ylabel("Speedup")
    ax4.set_title("Speedup")
    ax4.legend()
    ax4.grid(True)
    st.pyplot(fig4)

efficiency = speedup / df_scaling_two["tasks"]
fig5, ax5 = plt.subplots(figsize=(8, 5))
ax5.plot(
    df_scaling_two["tasks"],
    100 * efficiency,
    "o-",
)
ax5.set_xlabel("Tasks")
ax5.set_ylabel("Efficiency [%]")
ax5.set_title("Parallel efficiency")
ax5.grid(True)
st.pyplot(fig5)
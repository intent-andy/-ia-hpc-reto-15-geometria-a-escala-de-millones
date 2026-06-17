import streamlit as st
import pandas as pd
import os

@st.cache_data
def load_no_tilt_data():
    """Carga los resultados consolidados de la simulación base (No Tilt)."""
    paths = [
        "Two detector - No tilt/data/results/resumen_subtareas_array.csv",
        "data/results/resumen_subtareas_array.csv" 
    ]
    for path in paths:
        if os.path.exists(path):
            return pd.read_csv(path)
    return None

@st.cache_data
def load_tilted_acceptance():
    """Carga el resumen de aceptancia agrupado por ángulos (Tilted)."""
    path = "Two detector - Tilted/results/merged_acceptance.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

@st.cache_data
def load_tilted_angles():
    """Carga el registro masivo de todas las semillas y ángulos (Tilted)."""
    path = "Two detector - Tilted/results/all_angles.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

@st.cache_data
def load_scaling_data():
    """Carga las métricas de rendimiento HPC (Weak/Strong Scaling)."""
    paths = [
        "Two detector - Tilted/scaling/scaling_summary.csv",
        "Two detector/scaling/scaling_summary.csv",
        "data/results/tabla_scaling.csv"
    ]
    for path in paths:
        if os.path.exists(path):
            return pd.read_csv(path)
    return None
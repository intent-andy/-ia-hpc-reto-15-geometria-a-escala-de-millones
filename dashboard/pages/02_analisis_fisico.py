"""
02_analisis_fisico.py — Módulo de Análisis de Aceptancia y Eventos.

Este script renderiza las visualizaciones interactivas de las propiedades
físicas del detector MuNRA. Permite explorar la aceptancia geométrica
tanto en configuraciones fijas como en barridos angulares, propagando
las incertidumbres estadísticas.
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sys
from pathlib import Path

# Inclusión dinámica del directorio raíz del dashboard para importar el motor de datos
sys.path.append(str(Path(__file__).resolve().parent.parent))
import data_loader

st.set_page_config(page_title="Análisis Físico", layout="wide")
st.title("Análisis Físico: Aceptancia Geométrica")

# Carga de datos mediante caché
df_no_tilt = data_loader.load_no_tilt_data()
df_tilted_acc = data_loader.load_tilted_acceptance()
df_tilted_angles = data_loader.load_tilted_angles()

# División de la interfaz en pestañas lógicas
tab_fija, tab_angular = st.tabs(["Geometría Fija (No Tilt)", "Barrido Angular (Tilted)"])

# -----------------------------------------------------------------------------
# PESTAÑA 1: GEOMETRÍA FIJA (NO TILT)
# -----------------------------------------------------------------------------
with tab_fija:
    st.header("Resultados de Simulación Base")
    
    if df_no_tilt is not None:
        st.sidebar.header("Parámetros del Detector")
        Lx = st.sidebar.number_input("Ancho Lx (cm)", value=7.0, min_value=1.0, step=0.1)
        Ly = st.sidebar.number_input("Largo Ly (cm)", value=4.0, min_value=1.0, step=0.1)
        d = st.sidebar.number_input("Separación d (cm)", value=8.0, min_value=1.0, step=0.1)

        total_muons = int(df_no_tilt["n_muons"].sum())
        total_coincident = int(df_no_tilt["n_coincident"].sum())
        
        # Propagación de parámetros geométricos
        margin = 4.0 * d
        area_gen = (Lx + 2 * margin) * (Ly + 2 * margin)
        p_global = total_coincident / total_muons
        g_global = p_global * area_gen
        
        # Incertidumbre estadística
        sigma_p = np.sqrt((p_global * (1 - p_global)) / total_muons)
        sigma_g = sigma_p * area_gen

        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="Total Muones Simulados (N)", value=f"{total_muons:,}")
            st.metric(label="Coincidencias Registradas", value=f"{total_coincident:,}")
        with col2:
            st.metric(label="Aceptancia Global (G)", value=f"{g_global:.4f} cm²·sr")
            st.metric(label="Incertidumbre Absoluta (±)", value=f"{sigma_g:.4f} cm²·sr")

        st.info(f"Margen de error relativo de la medición: {(sigma_g / g_global) * 100:.5f}%")
        
        st.subheader("Registro de Subtareas (Metadatos de SLURM)")
        st.dataframe(df_no_tilt[["job_id", "node_id", "cores", "seed", "n_muons", "n_coincident", "wall_time_s"]], use_container_width=True)
    else:
        st.warning("Datos de configuración fija no encontrados. Verifique el pipeline analítico.")

# -----------------------------------------------------------------------------
# PESTAÑA 2: BARRIDO ANGULAR (TILTED)
# -----------------------------------------------------------------------------
with tab_angular:
    st.header("Estudio de Sensibilidad Angular")

    if df_tilted_acc is not None and df_tilted_angles is not None:
        
        col_graf1, col_graf2 = st.columns(2)
        
        with col_graf1:
            # Gráfico Interactivo 1: Aceptancia con Bandas de Error
            fig_acc = go.Figure()
            fig_acc.add_trace(go.Scatter(
                x=df_tilted_acc["angle"], 
                y=df_tilted_acc["acceptance_mean"],
                error_y=dict(type='data', array=df_tilted_acc["acceptance_std"], visible=True),
                mode='lines+markers',
                name='Aceptancia Media',
                line=dict(color='#1f77b4', width=2)
            ))
            fig_acc.update_layout(
                title="Aceptancia vs. Ángulo de Inclinación",
                xaxis_title="Ángulo del Detector [Grados]",
                yaxis_title="Aceptancia",
                template="plotly_white",
                hovermode="x unified"
            )
            st.plotly_chart(fig_acc, use_container_width=True)

        with col_graf2:
            # Gráfico Interactivo 2: Incertidumbre Relativa
            mask = df_tilted_acc["acceptance_mean"] > 0
            df_valid = df_tilted_acc[mask]
            rel_error = 100 * (df_valid["acceptance_std"] / df_valid["acceptance_mean"])
            
            fig_err = go.Figure()
            fig_err.add_trace(go.Scatter(
                x=df_valid["angle"], 
                y=rel_error,
                mode='lines+markers',
                name='Error Relativo',
                line=dict(color='#d62728', width=2)
            ))
            fig_err.update_layout(
                title="Incertidumbre Relativa Porcentual",
                xaxis_title="Ángulo del Detector [Grados]",
                yaxis_title="Error Relativo [%]",
                template="plotly_white"
            )
            st.plotly_chart(fig_err, use_container_width=True)

        st.divider()
        st.subheader("Clasificación de Eventos por Ángulo")

        # Agrupación y cálculo dinámico de proporciones
        grouped = df_tilted_angles.groupby("detector_angle").mean(numeric_only=True)
        angles = grouped.index
        frac_coinc = grouped["N_coinc"] / grouped["N_total"]
        frac_top = grouped["N_top_only"] / grouped["N_total"]
        frac_bottom = grouped["N_bottom_only"] / grouped["N_total"]
        frac_miss = grouped["N_miss"] / grouped["N_total"]

        # Gráfico Interactivo 3: Fracciones de eventos (Áreas apiladas para mejor visualización)
        fig_frac = go.Figure()
        fig_frac.add_trace(go.Scatter(x=angles, y=frac_coinc, mode='lines', stackgroup='one', name='Coincidencias', fillcolor='#2ca02c'))
        fig_frac.add_trace(go.Scatter(x=angles, y=frac_top, mode='lines', stackgroup='one', name='Sólo Superior', fillcolor='#ff7f0e'))
        fig_frac.add_trace(go.Scatter(x=angles, y=frac_bottom, mode='lines', stackgroup='one', name='Sólo Inferior', fillcolor='#9467bd'))
        fig_frac.add_trace(go.Scatter(x=angles, y=frac_miss, mode='lines', stackgroup='one', name='Fallos (Miss)', fillcolor='#7f7f7f'))

        fig_frac.update_layout(
            title="Distribución Integral de Trayectorias",
            xaxis_title="Ángulo del Detector [Grados]",
            yaxis_title="Fracción del Total de Eventos",
            template="plotly_white",
            hovermode="x unified"
        )
        st.plotly_chart(fig_frac, use_container_width=True)
        
    else:
        st.warning("Datos del barrido angular no encontrados. Asegúrese de haber consolidado los resultados Tilted.")
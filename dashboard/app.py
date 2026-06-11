import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

st.set_page_config(page_title="MuNRA - Dashboard Reto 15", layout="wide", page_icon="🔬")

st.title("🔬 Detector MuNRA: Aceptancia Geométrica y Scaling en SCALAC")
st.markdown("Análisis interactivo y monitoreo de la simulación Monte Carlo masiva ($\ge 10^9$ muones).")

# --- RUTAS DE ARCHIVOS ---
ruta_resumen = "data/results/resumen_subtareas_array.csv"
ruta_scaling = "data/results/tabla_scaling.csv"

# --- PANEL LATERAL: CONFIGURACIÓN GEOMÉTRICA ---
st.sidebar.header("📐 Geometría Activa del Detector")
Lx = st.sidebar.number_input("Ancho Lx (cm)", value=7.0, min_value=1.0, step=0.1)
Ly = st.sidebar.number_input("Largo Ly (cm)", value=4.0, min_value=1.0, step=0.1)
d = st.sidebar.number_input("Separación d (cm)", value=8.0, min_value=1.0, step=0.1)

# --- SECCIÓN 1: METRICAS DE ACEPTANCIA ---
st.header("📊 Resultados Estadísticos Consolidados")

if os.path.exists(ruta_resumen):
    df = pd.read_csv(ruta_resumen)
    
    # Cálculos macro integrados
    total_muons = int(df["n_muons"].sum())
    total_coincident = int(df["n_coincident"].sum())
    nodos_usados = df["node_id"].nunique()
    
    # Recalcular la aceptación global con la geometría del dashboard
    margin = 4.0 * d
    area_gen = (Lx + 2 * margin) * (Ly + 2 * margin)
    p_global = total_coincident / total_muons
    g_global = p_global * area_gen
    
    # Banda de confianza (Incertidumbre estadística binomial)
    sigma_p = np.sqrt((p_global * (1 - p_global)) / total_muons)
    sigma_g = sigma_p * area_gen

    # Despliegue de métricas visuales
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Muones Simulados (N)", value=f"{total_muons:,}")
    with col2:
        st.metric(label="Aceptancia Geométrica Global (G)", value=f"{g_global:.4f} ± {sigma_g:.4f} cm²·sr")
    with col3:
        st.metric(label="Nodos Físicos de SCALAC", value=nodos_usados)
        
    st.success(f"🎯 **Error estadístico relativo de la muestra:** {(sigma_g / g_global) * 100:.5f}%")
    
    # Mostrar tabla con el desglose por Job o Subtarea
    st.subheader("📋 Registro de ejecuciones recuperado de los metadatos")
    st.dataframe(df[["job_id", "node_id", "cores", "seed", "n_muons", "n_coincident", "acceptance_geom_cm2_sr", "wall_time_s"]])
    
else:
    st.warning("⚠️ El archivo 'resumen_subtareas_array.csv' no ha sido generado aún. Corre el pipeline de análisis después de simular.")

st.divider()

# --- SECCIÓN 2: RENDIMIENTO Y SCALING ---
st.header("💻 Análisis de Escalamiento en el Clúster (Strong/Weak Scaling)")

col_graph1, col_graph2 = st.columns(2)

if os.path.exists(ruta_scaling):
    df_scale = pd.read_csv(ruta_scaling)
    
    with col_graph1:
        st.subheader("Strong Scaling: Aceleración (Speedup)")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.plot(df_scale["nucleos"], df_scale["speedup"], "o-", label="Medido", color="dodgerblue", linewidth=2)
        ax.plot(df_scale["nucleos"], df_scale["nucleos"], "--", label="Ideal", color="gray", alpha=0.7)
        ax.set_xlabel("Número de Núcleos (CPUs)")
        ax.set_ylabel("Speedup")
        ax.legend()
        ax.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig)
        
    with col_graph2:
        st.subheader("Eficiencia de Paralelización")
        fig2, ax2 = plt.subplots(figsize=(5, 3.5))
        ax2.plot(df_scale["nucleos"], df_scale["eficiencia"] * 100, "s-", color="forestgreen", linewidth=2)
        ax2.axhline(60, color="crimson", linestyle="--", label="Umbral mínimo recomendado (60%)")
        ax2.set_xlabel("Número de Núcleos (CPUs)")
        ax2.set_ylabel("Eficiencia (%)")
        ax2.set_ylim(0, 110)
        ax2.legend()
        ax2.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig2)
        
    st.info("💡 **Régimen recomendado:** Basado en las curvas de eficiencia, el uso óptimo del clúster se defiende en el reporte analizando el punto donde la eficiencia se mantiene arriba del umbral crítico.")
else:
    st.info("💡 Las curvas de Strong/Weak scaling se activarán de forma interactiva una vez cargado el archivo 'tabla_scaling.csv' con las pruebas de sbatch.")

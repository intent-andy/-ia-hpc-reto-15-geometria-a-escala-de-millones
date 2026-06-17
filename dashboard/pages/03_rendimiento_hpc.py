"""
03_rendimiento_hpc.py — Módulo de Escalabilidad y Rendimiento Computacional.

Este script proporciona el panel analítico sobre el comportamiento algorítmico
de la simulación Monte Carlo dentro de la arquitectura del clúster SCALAC.
Evalúa métricas de throughput, speedup y eficiencia de paralelización.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import sys
from pathlib import Path

# Inclusión dinámica del directorio raíz del dashboard
sys.path.append(str(Path(__file__).resolve().parent.parent))
import data_loader

st.set_page_config(page_title="Rendimiento HPC", layout="wide")
st.title("Rendimiento HPC: Escalabilidad en Clúster")

df_scaling = data_loader.load_scaling_data()

if df_scaling is not None:
    # Extracción segura de la base temporal (T1) para las leyes de escalabilidad
    if 1 in df_scaling["tasks"].values:
        t1 = df_scaling.loc[df_scaling["tasks"] == 1, "runtime_mean"].iloc[0]
    else:
        # Prevención en caso de que no exista ejecución mononúcleo en la data
        t1 = df_scaling["runtime_mean"].max() 

    # Cálculos derivados
    df_scaling["speedup"] = t1 / df_scaling["runtime_mean"]
    df_scaling["eficiencia"] = (df_scaling["speedup"] / df_scaling["tasks"]) * 100

    col_res_1, col_res_2 = st.columns(2)
    with col_res_1:
        st.metric("Throughput Máximo Registrado", f"{df_scaling['throughput_total'].max():,.2f} muones/s")
    with col_res_2:
        st.metric("Tiempo de ejecución real mínimo", f"{df_scaling['runtime_mean'].min():.4f} s")

    st.divider()

    # Disposición de métricas en cuadrícula 2x2
    col_graf1, col_graf2 = st.columns(2)
    col_graf3, col_graf4 = st.columns(2)

    with col_graf1:
        # Gráfico Interactivo 1: Tasa de Procesamiento Total
        fig_tp = px.line(
            df_scaling, x="tasks", y="throughput_total", 
            markers=True, 
            title="Throughput Agregado del Sistema",
            labels={"tasks": "Número de Tareas Concurrentes", "throughput_total": "Tasa Total [muones/s]"}
        )
        fig_tp.update_traces(line_color='#2ca02c')
        fig_tp.update_layout(template="plotly_white")
        st.plotly_chart(fig_tp, use_container_width=True)

    with col_graf2:
        # Gráfico Interactivo 2: Tiempos de Ejecución
        fig_rt = px.line(
            df_scaling, x="tasks", y="runtime_mean", 
            markers=True, 
            title="Curva de Tiempo de Ejecución Promedio",
            labels={"tasks": "Número de Tareas Concurrentes", "runtime_mean": "Tiempo de Ejecución Real [s]"}
        )
        fig_rt.update_traces(line_color='#1f77b4')
        fig_rt.update_layout(template="plotly_white")
        st.plotly_chart(fig_rt, use_container_width=True)

    with col_graf3:
        # Gráfico Interactivo 3: Aceleración (Speedup) vs. Ideal
        fig_sp = go.Figure()
        # Línea de aceleración medida
        fig_sp.add_trace(go.Scatter(
            x=df_scaling["tasks"], y=df_scaling["speedup"],
            mode='lines+markers', name='Medido', line=dict(color='#d62728', width=2)
        ))
        # Línea teórica ideal (Ley de escalabilidad lineal)
        fig_sp.add_trace(go.Scatter(
            x=df_scaling["tasks"], y=df_scaling["tasks"],
            mode='lines', name='Ideal Lineal', line=dict(color='gray', dash='dash')
        ))
        fig_sp.update_layout(
            title="Aceleración del Algoritmo (Speedup)",
            xaxis_title="Número de Tareas Concurrentes",
            yaxis_title="Speedup (T1 / TN)",
            template="plotly_white", hovermode="x unified"
        )
        st.plotly_chart(fig_sp, use_container_width=True)

    with col_graf4:
        # Gráfico Interactivo 4: Eficiencia de Paralelización
        fig_eff = go.Figure()
        fig_eff.add_trace(go.Scatter(
            x=df_scaling["tasks"], y=df_scaling["eficiencia"],
            mode='lines+markers', name='Eficiencia Operativa', line=dict(color='#ff7f0e', width=2)
        ))
        # Línea de corte crítico recomendada en HPC
        fig_eff.add_hline(y=60, line_dash="dash", line_color="crimson", annotation_text="Umbral Crítico (60%)")
        
        fig_eff.update_layout(
            title="Eficiencia de Paralelización",
            xaxis_title="Número de Tareas Concurrentes",
            yaxis_title="Eficiencia [%]",
            template="plotly_white", yaxis=dict(range=[0, 110])
        )
        st.plotly_chart(fig_eff, use_container_width=True)

    # Tabla de datos crudos
    st.subheader("Auditoría de Métricas de Escalabilidad")
    st.dataframe(
        df_scaling[["tasks", "num_runs", "total_muons", "runtime_mean", "throughput_total", "speedup", "eficiencia"]],
        use_container_width=True
    )

else:
    st.warning("Datos de escalabilidad no encontrados. Verifique las rutas en el motor de carga de datos.")
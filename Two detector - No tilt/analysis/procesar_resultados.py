#!/usr/bin/env python3
"""
procesar_resultados.py — Pipeline de análisis para consolidar los resultados
del SLURM Array Job y calcular la aceptancia integrada con su banda de confianza.
"""

import os
import json
import glob
import numpy as np
import pandas as pd

def consolidar_simulaciones(carpeta_resultados):
    """
    Busca los archivos JSON de salidas de múltiples nodos y los reúne
    en un único DataFrame para aplicar estadísticas globales.
    """
    # Buscar todos los archivos JSON generados por el array job o pruebas individuales
    archivos_json = glob.glob(os.path.join(carpeta_resultados, "res_*.json"))
    
    if not archivos_json:
        print(f"No se encontraron archivos JSON en {carpeta_resultados}")
        return None

    print(f"Procesando {len(archivos_json)} archivos de simulación...")
    
    datos_completos = []
    
    for archivo in archivos_json:
        try:
            with open(archivo, "r") as f:
                data = json.load(f)
                
                # Desempaquetar la estructura del JSON incluyendo los metadatos de HPC
                fila = {
                    "job_id": data["hpc_metadata"]["job_id"],
                    "node_id": data["hpc_metadata"]["node_id"],
                    "cores": data["hpc_metadata"]["cores_allocated"],
                    "commit": data["hpc_metadata"]["commit_hash"],
                    "seed": data["config"]["seed"],
                    "n_muons": data["config"]["n_muons"],
                    "Lx_cm": data["config"]["Lx_cm"],
                    "Ly_cm": data["config"]["Ly_cm"],
                    "d_cm": data["config"]["d_cm"],
                    "n_coincident": data["results"]["n_coincident"],
                    "accept_prob": data["results"]["accept_prob"],
                    "acceptance_geom_cm2_sr": data["results"]["acceptance_geom_cm2_sr"],
                    "wall_time_s": data["results"]["wall_time_s"],
                    "rate_MHz": data["results"]["rate_MHz"]
                }
                datos_completos.append(fila)
        except Exception as e:
            print(f" Error al leer el archivo {archivo}: {e}")
            
    df = pd.DataFrame(datos_completos)
    return df

def calcular_metricas_globales(df):
    """
    Calcula la varianza, error binomial y desempeño acumulado del clúster
    al agregar las operaciones independientes del SLURM array.
    """
    # Parámetros geométricos (tomados de la primera corrida como referencia)
    Lx = df["Lx_cm"].iloc[0]
    Ly = df["Ly_cm"].iloc[0]
    d = df["d_cm"].iloc[0]
    
    # Recalcular el área de generación exacta del Monte Carlo
    margin = 4.0 * d
    area_gen = (Lx + 2 * margin) * (Ly + 2 * margin)

    # 1. Consolidación estadística masiva (Suma de sucesos de Bernoulli)
    total_muons = df["n_muons"].sum()
    total_coincident = df["n_coincident"].sum()
    
    # Probabilidad integrada global
    p_global = total_coincident / total_muons
    
    # Aceptancia geométrica integrada global (G = p * A_gen)
    g_global = p_global * area_gen
    
    # 2. Cálculo de la Banda de Confianza (Incertidumbre Estadística Binomial)
    # Al ser un proceso de acierto/fallo, la desviación estándar de la proporción es:
    sigma_p = np.sqrt((p_global * (1 - p_global)) / total_muons)
    sigma_g = sigma_p * area_gen  # Propagación lineal al multiplicar por la constante del área
    
    # 3. Métricas de rendimiento acumuladas en el clúster
    total_wall_time = df["wall_time_s"].sum()
    mean_rate_mhz = df["rate_MHz"].mean()
    nodos_usados = df["node_id"].nunique()
    
    print("\n" + "="*50)
    print("COHORTES DE SIMULACIÓN CONSOLIDADAS")
    print("="*50)
    print(f"Geometría MuNRA: Lx={Lx} cm, Ly={Ly} cm, d={d} cm")
    print(f"Universo de datos (N): {total_muons:,} muones simulados")
    print(f"Coincidencias totales registradas: {total_coincident:,}")
    print(f"Nodos físicos involucrados: {nodos_usados}")
    print("-"*50)
    print("Aceptancia Geométrica Global (G):")
    print(f"    G = {g_global:.5f} ± {sigma_g:.5f} cm²·sr")
    print(f"Error estadístico relativo: {(sigma_g / g_global) * 100:.5f}%")
    print("-"*50)
    print(f"Tiempo de cómputo acumulado (Wall time): {total_wall_time:.2f} s")
    print(f"Tasa media de procesamiento: {mean_rate_mhz:.2f} MHz")
    print("="*50)
    
    return {
        "total_muons": total_muons,
        "g_global": g_global,
        "sigma_g": sigma_g
    }

if __name__ == "__main__":
    # Carpeta por defecto donde caen las simulaciones
    carpeta_res = "data/results/"
    
    df_sims = consolidar_simulaciones(carpeta_res)
    
    if df_sims is not None:
        # Guardar la tabla consolidada para que el Dashboard la lea de forma instantánea
        os.makedirs(carpeta_res, exist_ok=True)
        csv_salida = os.path.join(carpeta_res, "resumen_subtareas_array.csv")
        df_sims.to_csv(csv_salida, index=False)
        print(f"Resumen de subtareas exportado a: {csv_salida}")
        
        # Calcular e imprimir el reporte científico
        calcular_metricas_globales(df_sims)
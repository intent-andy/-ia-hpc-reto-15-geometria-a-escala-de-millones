#!/usr/bin/env python3
"""
munra_mc.py — Simulación Monte Carlo de aceptancia geométrica del MuNRA.
Captura metadatos de SLURM y Git requeridos por el Reto 15.

Este script asume dos planos detectores paralelos y fijos sin inclinación.
"""
import numpy as np
import argparse
import json
import time
import os
import socket
import subprocess

def sample_cos2theta(n, rng):
    """Muestreo exacto de θ con PDF p(θ) = 3 cos²θ sinθ, θ ∈ [0, π/2]."""
    # Genera un vector de números pseudoaleatorios uniformes [0, 1)
    u = rng.random(n)
    # Aplica la transformación inversa de la función de distribución acumulada (CDF)
    return np.arccos((1.0 - u) ** (1.0 / 3.0))

def get_git_commit():
    """Obtiene el hash corto del commit actual de Git para trazabilidad HPC."""
    try:
        # Ejecuta el comando git y decodifica la salida estándar
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode("utf-8").strip()
    except Exception:
        # Si no hay repositorio o falla el comando, retorna un valor por defecto
        return "no-git-repository"

def simulate(n_muons, Lx=7.0, Ly=4.0, d=8.0, seed=42):
    """
    Simula el paso de muones cósmicos por dos planos rectangulares.
    Captura métricas físicas y metadatos del entorno HPC.
    """
    # Inicializa el generador de números aleatorios con la semilla indicada
    rng = np.random.default_rng(seed)
    # Marca de tiempo para medir el coste computacional
    t0 = time.time()

    # 1) Definir área de generación
    # Se añade un margen de 4 veces la distancia para asegurar que trayectorias oblicuas no queden por fuera
    margin = 4.0 * d
    side_x_gen = Lx + 2 * margin
    side_y_gen = Ly + 2 * margin
    area_gen = side_x_gen * side_y_gen

    # 2) Generar posiciones iniciales en el plano superior (z = 0)
    # Posicionamiento uniforme en la ventana ampliada
    x0 = rng.uniform(-side_x_gen/2, side_x_gen/2, n_muons)
    y0 = rng.uniform(-side_y_gen/2, side_y_gen/2, n_muons)

    # 3) Muestrear dirección: θ ~ cos²θ, φ ~ U(0, 2π)
    theta = sample_cos2theta(n_muons, rng)
    phi   = rng.uniform(0, 2*np.pi, n_muons)

    # Pendientes de la trayectoria para extrapolación lineal 3D
    tx = np.tan(theta) * np.cos(phi)
    ty = np.tan(theta) * np.sin(phi)

    # 4) Calcular posición de impacto en el plano inferior (z = d)
    x1 = x0 + tx * d
    y1 = y0 + ty * d

    # 5) Evaluar coincidencia
    half_x = Lx / 2.0
    half_y = Ly / 2.0
    
    # Máscaras booleanas: verifican si el impacto (x,y) entra en los límites del detector activo
    hit_top    = (np.abs(x0) <= half_x) & (np.abs(y0) <= half_y)
    hit_bottom = (np.abs(x1) <= half_x) & (np.abs(y1) <= half_y)
    
    # Coincidencia exitosa si atraviesa ambos planos
    coincident = hit_top & hit_bottom

    # Contabiliza eventos exitosos
    n_coincident = int(coincident.sum())
    # Relación de éxito (probabilidad geométrica observada)
    accept_prob  = n_coincident / n_muons
    # Aceptancia = Probabilidad observada * Área de generación original
    acceptance_geom = accept_prob * area_gen

    # Calculo del tiempo de muro de la simulación iterativa
    wall_time = time.time() - t0
    
    # --- CAPTURA DE METADATOS DE ENTORNO (HPC & GIT) ---
    job_id = os.environ.get("SLURM_JOB_ID", "local")
    # Si es un Array Job, extrae el ID de la subtarea específica
    array_task_id = os.environ.get("SLURM_ARRAY_TASK_ID", None)
    if array_task_id:
        job_id = f"{os.environ.get('SLURM_ARRAY_JOB_ID')}_{array_task_id}"

    cpus_assigned = os.environ.get("SLURM_CPUS_PER_TASK", "1")
    node_name = os.environ.get("SLURMD_NODENAME", socket.gethostname())
    git_hash = get_git_commit()
    
    # Retorna un diccionario con datos serializables
    return {
        "config": {
            "Lx_cm": Lx, 
            "Ly_cm": Ly, 
            "d_cm": d,
            "seed": seed, 
            "n_muons": n_muons
        },
        "hpc_metadata": {
            "job_id": job_id,
            "cores_allocated": int(cpus_assigned),
            "node_id": node_name,
            "commit_hash": git_hash
        },
        "results": {
            "n_coincident": n_coincident,
            "accept_prob": accept_prob,
            "acceptance_geom_cm2_sr": acceptance_geom,
            "wall_time_s": round(wall_time, 4),
            "rate_MHz": round(n_muons / wall_time / 1e6, 2)
        }
    }

if __name__ == "__main__":
    # Configuración de CLI y argumentos del script
    p = argparse.ArgumentParser(description="Simulación Monte Carlo MuNRA")
    p.add_argument("-n", "--n-muons", type=int, default=10_000_000, help="Número de muones")
    p.add_argument("--seed", type=int, default=42, help="Semilla RNG")
    p.add_argument("-o", "--output", type=str, default="resultado_mc.json", help="Archivo de salida")
    args = p.parse_args()

    print(f"Iniciando simulación con {args.n_muons:,} muones...")
    res = simulate(args.n_muons, seed=args.seed)
    
    # Crear carpetas de salida si no existen (útil para estructuras complejas)
    output_dir = os.path.dirname(args.output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        
    # Guardar resultados estructurados
    with open(args.output, "w") as f:
        json.dump(res, f, indent=2)
    
    print(f"Simulación completada en {res['results']['wall_time_s']} s")
    print(f"Aceptancia geométrica: {res['results']['acceptance_geom_cm2_sr']:.4f} cm²·sr")
    print(f"Resultados e historial HPC guardados en: {args.output}")
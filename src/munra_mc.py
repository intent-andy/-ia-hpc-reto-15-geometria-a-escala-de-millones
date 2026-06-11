#!/usr/bin/env python3
"""
munra_mc.py — Simulación Monte Carlo de aceptancia geométrica del MuNRA.
Geometría rectangular (7x4 cm) con separación provisional de 8 cm.
"""
import numpy as np
import argparse
import json
import time

def sample_cos2theta(n, rng):
    """Muestreo exacto de θ con PDF p(θ) = 3 cos²θ sinθ, θ ∈ [0, π/2]."""
    u = rng.random(n)
    return np.arccos((1.0 - u) ** (1.0 / 3.0))

def simulate(n_muons, Lx=7.0, Ly=4.0, d=8.0, seed=42):
    """
    Simula el paso de muones cósmicos por dos planos rectangulares.
    
    Parámetros:
      n_muons : número de muones a generar
      Lx, Ly  : dimensiones del centellador (cm)
      d       : separación entre planos (cm) [PROVISIONAL: 8.0]
      seed    : semilla para reproducibilidad
    """
    rng = np.random.default_rng(seed)
    t0 = time.time()

    # 1) Definir área de generación (más grande que el detector para captar ángulos)
    # Usamos un margen de 4*d para cubrir ángulos hasta ~75 grados con alta probabilidad
    margin = 4.0 * d
    side_x_gen = Lx + 2 * margin
    side_y_gen = Ly + 2 * margin
    area_gen = side_x_gen * side_y_gen

    # 2) Generar posiciones iniciales en el plano superior (z = 0)
    x0 = rng.uniform(-side_x_gen/2, side_x_gen/2, n_muons)
    y0 = rng.uniform(-side_y_gen/2, side_y_gen/2, n_muons)

    # 3) Muestrear dirección: θ ~ cos²θ, φ ~ U(0, 2π)
    theta = sample_cos2theta(n_muons, rng)
    phi   = rng.uniform(0, 2*np.pi, n_muons)

    # Pendientes de la trayectoria (z crece hacia abajo)
    tx = np.tan(theta) * np.cos(phi)
    ty = np.tan(theta) * np.sin(phi)

    # 4) Calcular posición de impacto en el plano inferior (z = d)
    x1 = x0 + tx * d
    y1 = y0 + ty * d

    # 5) Evaluar coincidencia (ambos impactos dentro del área activa)
    half_x = Lx / 2.0
    half_y = Ly / 2.0
    
    hit_top    = (np.abs(x0) <= half_x) & (np.abs(y0) <= half_y)
    hit_bottom = (np.abs(x1) <= half_x) & (np.abs(y1) <= half_y)
    coincident = hit_top & hit_bottom

    n_coincident = int(coincident.sum())
    accept_prob  = n_coincident / n_muons

    # Aceptancia geométrica (G) en cm²·sr
    # Nota: Como integramos sobre 2π sr (hemisferio superior), G = prob * area_gen
    acceptance_geom = accept_prob * area_gen

    wall_time = time.time() - t0
    
    return {
        "config": {
            "Lx_cm": Lx, "Ly_cm": Ly, "d_cm": d,
            "seed": seed, "n_muons": n_muons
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
    p = argparse.ArgumentParser(description="Simulación Monte Carlo MuNRA")
    p.add_argument("-n", "--n-muons", type=int, default=10_000_000, help="Número de muones")
    p.add_argument("--seed", type=int, default=42, help="Semilla RNG")
    p.add_argument("-o", "--output", type=str, default="resultado_mc.json", help="Archivo de salida")
    args = p.parse_args()

    print(f" Iniciando simulación con {args.n_muons:,} muones...")
    res = simulate(args.n_muons, seed=args.seed)
    
    # Guardar resultados
    with open(args.output, "w") as f:
        json.dump(res, f, indent=2)
    
    print(f"✅ Simulación completada en {res['results']['wall_time_s']} s")
    print(f"📊 Aceptancia geométrica: {res['results']['acceptance_geom_cm2_sr']:.4f} cm²·sr")
    print(f"💾 Resultados guardados en {args.output}")
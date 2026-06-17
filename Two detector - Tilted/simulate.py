"""
Script de Monte Carlo con geometría variable (Tilted).
Ejecuta la lógica de muestreo por rechazo en contraposición 
al algoritmo inverso directo de la versión fija.
"""
import os
import subprocess
import time
import csv
import argparse
import numpy as np

from geometry import (
    DetectorPlane,
    MuNRA,
)


parser = argparse.ArgumentParser()

# Especifica la carga de la simulación
parser.add_argument(
    "--n",
    type=int,
    default=10000,
)

# Control de semilla pseudoaleatoria
parser.add_argument(
    "--seed",
    type=int,
    default=1000,
)

# Parámetro crítico: desviación geométrica a probar en la placa inferior
parser.add_argument(
    "--detector-angle",
    type=float,
    default=90.0,
)

# Opción extra de almacenamiento pesado (en caso de requerir debugging de trazas)
parser.add_argument(
    "--save-events",
    action="store_true",
)

# Ubicación para volcado de CSVs
parser.add_argument(
    "--output-dir",
    type=str,
    default="results",
)

# Etiquetas que organizarán jerárquicamente subcarpetas
parser.add_argument(
    "--tag",
    type=str,
    default="",
)

args = parser.parse_args()

DETECTOR_DISTANCE = 80.0

GEN_X_MIN = -100.0
GEN_X_MAX = 100.0

GEN_Y_MIN = -100.0
GEN_Y_MAX = 100.0

# Área bidimensional total asignada para la precipitación de muones
GEN_AREA = (
    (GEN_X_MAX - GEN_X_MIN)
    *
    (GEN_Y_MAX - GEN_Y_MIN)
)

# Aplicación trigonométrica sobre el vector de ángulo seleccionado (rads)
alpha = np.radians(
    args.detector_angle
)

# Modificadores espaciales aplicables a la placa interior (Traslación/Rotación)
dx_detector = (
    -DETECTOR_DISTANCE
    * np.cos(alpha)
)

dz_detector = (
    DETECTOR_DISTANCE
    * np.sin(alpha)
)

# Recolección silenciosa de variables de sistema para HPC
job_id = os.getenv(
    "SLURM_JOB_ID",
    "local"
)

cpus = os.getenv(
    "SLURM_CPUS_PER_TASK",
    "1"
)

node = os.getenv(
    "SLURMD_NODENAME",
    "local"
)

# Intenta obtener de manera segura la firma del repositorio activo
try:
    commit_hash = (
        subprocess.check_output(
            [
                "git",
                "rev-parse",
                "--short",
                "HEAD",
            ], 
		stderr=subprocess.DEVNULL,
        )
        .decode()
        .strip()
    )
except Exception:
    commit_hash = "unknown"


np.random.seed(args.seed)


# Instanciación y disposición del modelo físico en clase MuNRA
detector = MuNRA(
    top=DetectorPlane(
        lx=70,
        ly=40,
	x=0.0,
        z=0.0,
	thickness=8,
    ),

    bottom=DetectorPlane(
        lx=70,
        ly=40,
	x=dx_detector,
        z=-dz_detector,
	thickness=8,
    ),
)


def sample_theta():
    """Muestreo de Aceptación y Rechazo para p(theta) = cos^2(theta)."""
    while True:

        theta = np.random.uniform(
            0,
            np.pi/2,
        )

        y = np.random.uniform(
            0,
            1,
        )

        # Condición de aceptación probabilística
        if y < np.cos(theta)**2:
            return theta

def sample_phi():
    """Ángulo azimutal isotrópico (0 a 2*pi)."""
    return np.random.uniform(
        0,
        2*np.pi,
    )

def simulate_event():
    """Unificador general para un único tiro montecarlo con las condiciones establecidas."""
    x0 = np.random.uniform(
        GEN_X_MIN,
        GEN_X_MAX,
    )

    y0 = np.random.uniform(
        GEN_Y_MIN,
        GEN_Y_MAX,
    )

    theta = sample_theta()
    phi = sample_phi()

    # Función polimórfica que devuelve diccionario o tipo None
    event = detector.intersects(
        x0,
        y0,
        theta,
        phi,
    )

    if event is None:
        return None

    return event

start_timestamp = time.time()

t0 = time.time()
cpu0 = time.process_time()

# Inicialización de contadores desagregados para dashboard Tilted
N_coinc = 0
N_top_only = 0
N_bottom_only = 0
N_miss = 0

if args.save_events:
    events = []

# Iterador principal y procesador por volumen de lanzamientos
for _ in range(args.n):

    event = simulate_event()

    # Evaluación anticipada si no pasa nada
    if event is None:

        N_miss += 1

        continue

    if args.save_events:
        events.append(event)    

    # Lógica condicional de las colisiones volumétricas detectadas
    if event["event_type"] == "coinc":

        N_coinc += 1

    elif event["event_type"] == "top_only":

        N_top_only += 1

    else:

        N_bottom_only += 1

t1 = time.time()
cpu1 = time.process_time()

# Ecuación empírica fundamental de probabilidad
acceptance = N_coinc / args.n

end_timestamp = time.time()

runtime = t1 - t0

cpu_time = cpu1 - cpu0

# Variable empleada para los estudios Weak/Strong Scaling de SLURM
muons_per_second = (
    args.n / runtime
)

print("seed:", args.seed)
print("N:", args.n)
print("N_coinc:", N_coinc)
print("N_top_only:", N_top_only)
print("N_bottom_only:", N_bottom_only)
print("N_miss:", N_miss)
print("acceptance:", acceptance)
print("runtime:", runtime)
print("muons_per_second:",muons_per_second)
print("job_id:", job_id)
print("cpus:", cpus)
print("node:", node)
print("commit:", commit_hash)

os.makedirs(
    args.output_dir,
    exist_ok=True,
)

# Reglas de padding con ceros para nombres legibles y organizados (ej: angle_090)
angle_tag = (
    f"{int(args.detector_angle):03d}"
)

angle_dir = (
    f"{args.output_dir}/{args.tag}/angle_{angle_tag}"
)

os.makedirs(
    f"{angle_dir}/summary",
    exist_ok=True,
) 

# Extracción a disco físico para posprocesamiento de pandas
with open(
    f"{angle_dir}/summary/summary_seed_{args.seed}.csv","w",
    newline=""
) as f:

    writer = csv.writer(f)

    # Nomenclatura base de cabeceras operativas
    writer.writerow([
        "seed",
        "detector_angle",
        "detector_distance",
        "generation_area_cm2",
        "dx_detector",
        "dz_detector",
        "N_total",
        "N_coinc",
        "N_top_only",
        "N_bottom_only",
        "N_miss",
        "acceptance",
        "cpu_time",
        "runtime",
        "start_timestamp",
        "end_timestamp",
        "muons_per_second",
        "job_id",
        "cpus",
        "node",
        "commit_hash",
    ])

    # Emisión atómica de los registros finales
    writer.writerow([
        args.seed,
        args.detector_angle,
        DETECTOR_DISTANCE,
        GEN_AREA,
        dx_detector,
        dz_detector,
        args.n,
        N_coinc,
        N_top_only,
        N_bottom_only,
        N_miss,
        acceptance,
        cpu_time,
        runtime,
        start_timestamp,
        end_timestamp,
        muons_per_second,
        job_id,
        cpus,
        node,
        commit_hash,
    ])
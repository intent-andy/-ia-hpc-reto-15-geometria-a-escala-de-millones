"""
Agrupa y sumariza las estadísticas de las simulaciones por cada nivel
discreto del ángulo del detector, calculando desviaciones estándar e integraciones medias.
"""
import csv
import glob
import os
from collections import defaultdict
import statistics

# Uso del patrón defaultdict simplificando las comprobaciones de key repetida
angle_data = defaultdict(list)

files = glob.glob(
    "results/angle_*/summary/*.csv"
)

# Llena la estructura angle_data agrupando
for filename in files:

    with open(filename) as f:

        reader = csv.DictReader(f)

        for row in reader:

            angle = float(
                row["detector_angle"]
            )

            angle_data[angle].append(row)

with open(
    "results/merged_acceptance.csv",
    "w",
    newline=""
) as f:

    writer = csv.writer(f)

    # Cabeceras específicas para despliegue gráfico
    writer.writerow([
        "angle",
        "num_seeds",
        "total_muons",
        "total_coinc",
        "acceptance_mean",
        "acceptance_std",
        "runtime_mean",
    ])

    for angle in sorted(angle_data):

        rows = angle_data[angle]

        # Conversiones dinámicas necesarias al sumar matrices extraídas de CSV (Strings numéricos)
        total_muons = sum(
            int(r["N_total"])
            for r in rows
        )

        total_coinc = sum(
            int(r["N_coinc"])
            for r in rows
        )

        acceptances = [
            float(r["acceptance"])
            for r in rows
        ]

        runtimes = [
            float(r["runtime"])
            for r in rows
        ]

        writer.writerow([
            angle,
            len(rows),
            total_muons,
            total_coinc,
            # Media simple
            statistics.mean(
                acceptances
            ),
            # Desviación para barra de error estadístico (banda de confianza)
            statistics.stdev(
                acceptances
            ),
            statistics.mean(
                runtimes
            ),
        ])

print(
    "Merged",
    len(files),
    "summary files"
)
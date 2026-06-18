"""
Condensa los resultados originados dentro de la carpeta escalar ('scaling/')
donde se corren los jobs Weak Scaling, contabilizando recursos paralelos y Throughput.
"""
import csv
import glob
import os
from collections import defaultdict
import statistics

scaling_data = defaultdict(list)

files = glob.glob(
    "scaling/weak_*/angle_*/summary/*.csv"
)
for filename in files:

    # Normaliza la ruta para que funcione tanto en Windows como en Linux
    parts = filename.replace("\\", "/").split("/")

    weak_tag = parts[1]      # weak_1, weak_2, ...

    # Indexado de los jobs con partición de cadenas (separa 'weak' y el entero)
    ntasks = int(
        weak_tag.split("_")[1]
    )

    with open(filename) as f:

        reader = csv.DictReader(f)

        for row in reader:

            scaling_data[ntasks].append(row)

os.makedirs(
    "scaling",
    exist_ok=True,
)

with open(
    "scaling/scaling_summary.csv",
    "w",
    newline=""
) as f:

    writer = csv.writer(f)

    writer.writerow([
        "tasks",
        "num_runs",
        "total_muons",
        "runtime_mean",
        "runtime_std",
        "throughput_mean",
        "throughput_total",
    ])

    for ntasks in sorted(scaling_data):

        rows = scaling_data[ntasks]

        runtimes = [
            float(r["runtime"])
            for r in rows
        ]

        throughputs = [
            float(r["muons_per_second"])
            for r in rows
        ]

        total_muons = sum(
            int(r["N_total"])
            for r in rows
        )

        writer.writerow([
            ntasks,
            len(rows),
            total_muons,
            statistics.mean(runtimes),
            # Cláusula para evitar error si solo hubo 1 corrida en la prueba actual
            statistics.stdev(runtimes)
            if len(runtimes) > 1 else 0.0,
            statistics.mean(throughputs),
            sum(throughputs),
        ])

print(
    "Scaling summary saved to:"
)

print(
    "scaling/scaling_summary.csv"
)
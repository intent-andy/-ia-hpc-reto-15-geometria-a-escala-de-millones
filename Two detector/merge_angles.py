import csv
import glob
import os

files = sorted(
    glob.glob(
        "results/angle_*/summary/summary_seed_*.csv"
    )
)

rows = []

for filename in files:

    with open(filename) as f:

        reader = csv.DictReader(f)

        for row in reader:

            rows.append(row)

print(
    "Archivos encontrados:",
    len(files)
)

print(
    "Filas totales:",
    len(rows)
)

if len(rows) == 0:

    raise RuntimeError(
        "No se encontraron archivos summary."
    )

with open(
    "results/all_angles.csv",
    "w",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=rows[0].keys()
    )

    writer.writeheader()

    writer.writerows(rows)

print(
    "Guardado:",
    "results/all_angles.csv"
)

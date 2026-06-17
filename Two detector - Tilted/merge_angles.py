"""
Consolida todos los resúmenes granulares de diferentes semillas en un gran
archivo CSV ('all_angles') para consumo fácil desde la aplicación en Streamlit.
"""
import csv
import glob
import os

# Recopila todos los archivos que contengan la palabra summary independientemente de la carpeta angle_*
files = sorted(
    glob.glob(
        "results/angle_*/summary/summary_seed_*.csv"
    )
)

rows = []

# Iteración y copia de datos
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

# Interrupción defensiva del proceso si el patrón glob devolvió un conjunto vacío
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
        # Reutilización directa del diccionario extraído por el objeto DictReader original
        fieldnames=rows[0].keys()
    )

    writer.writeheader()

    # Escritura masiva para aceleración
    writer.writerows(rows)

print(
    "Guardado:",
    "results/all_angles.csv"
)
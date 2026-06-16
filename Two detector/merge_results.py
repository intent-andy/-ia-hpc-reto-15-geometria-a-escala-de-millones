import csv
import glob
import os
from collections import defaultdict
import statistics

angle_data = defaultdict(list)

files = glob.glob(
    "results/angle_*/summary/*.csv"
)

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
            statistics.mean(
                acceptances
            ),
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

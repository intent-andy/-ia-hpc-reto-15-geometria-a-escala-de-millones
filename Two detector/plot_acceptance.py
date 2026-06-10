import csv
import numpy as np
import matplotlib.pyplot as plt


acceptances = []


with open("results/all_results.csv") as f:

    reader = csv.DictReader(f)

    for row in reader:

        acceptances.append(
            float(
                row["acceptance"]
            )
        )


acceptances = np.array(
    acceptances
)


mean = np.mean(
    acceptances
)

std = np.std(
    acceptances,
    ddof=1,
)

stderr = std / np.sqrt(
    len(acceptances)
)


print("mean =", mean)
print("std =", std)
print("stderr =", stderr)


plt.figure(
    figsize=(7,5)
)

plt.hist(
    acceptances,
    bins="auto",
)

plt.axvline(
    mean,
    linestyle="--",
    label=f"mean = {mean:.5f}",
)

plt.xlabel(
    "Acceptance"
)

plt.ylabel(
    "Frequency"
)

plt.title(
    "MuNRA Monte Carlo acceptance"
)

plt.legend()

plt.show()

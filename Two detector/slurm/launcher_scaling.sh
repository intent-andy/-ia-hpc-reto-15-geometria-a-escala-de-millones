#!/bin/bash

for N in 1 2 4 8 16
do
    echo "Launching weak scaling with $N tasks"

    sbatch \
        --array=0-$((N-1)) \
        --export=ALL,NTASKS=$N \
        slurm/run_scaling.sh
done

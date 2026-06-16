#!/bin/bash

for ANGLE in $(seq 5 5 90)
do
    echo "Submitting angle ${ANGLE}"

    sbatch \
        --export=ALL,ANGLE=$ANGLE \
        ./slurm/run_array.sh
done

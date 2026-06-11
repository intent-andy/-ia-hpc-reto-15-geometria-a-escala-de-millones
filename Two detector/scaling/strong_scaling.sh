#!/bin/bash

for NTASKS in 1 2 4 8 16
do

    NMUONS=$((100000000 / NTASKS))

    sbatch \
        --array=0-$((NTASKS-1)) \
        --export=ALL,NMUONS=$NMUONS \
        slurm/run_scaling.sh

done

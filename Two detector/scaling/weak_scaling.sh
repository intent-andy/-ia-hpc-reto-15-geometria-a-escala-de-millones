#!/bin/bash

for NTASKS in 1 2 4 8 16
do

    sbatch \
        --array=0-$((NTASKS-1)) \
        --export=ALL,NMUONS=10000000 \
        slurm/run_scaling.sh

done

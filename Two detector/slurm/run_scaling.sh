#!/bin/bash
#SBATCH --job-name=munra_scaling
#SBATCH --array=0-15
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=01:00:00
#SBATCH --output=slurm/logs/scaling_%A_%a.out

NMUONS=10000000

SEED=$((42 + SLURM_ARRAY_TASK_ID))

cd ~/munra-hpc

python3 simulate.py \
    --n $NMUONS \
    --seed $SEED \
    --detector-angle 90 \
    --output-dir scaling/weak_${NTASKS}

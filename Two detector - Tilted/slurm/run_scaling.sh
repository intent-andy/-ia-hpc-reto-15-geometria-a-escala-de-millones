#!/bin/bash
#SBATCH --job-name=munra_scaling
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=01:00:00
#SBATCH --output=slurm/logs/scaling_%A_%a.out

NMUONS=10000000

SEED=$((1 + SLURM_ARRAY_TASK_ID))

cd $SLURM_SUBMIT_DIR

python3 simulate.py \
    --n $NMUONS \
    --seed $SEED \
    --detector-angle 90 \
    --output-dir scaling \
    --tag weak_${NTASKS}

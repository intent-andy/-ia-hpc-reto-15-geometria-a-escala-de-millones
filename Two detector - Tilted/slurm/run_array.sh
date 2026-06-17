#!/bin/bash
#SBATCH --job-name=munra
#SBATCH --array=0-99
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:20:00
#SBATCH --output=slurm/logs/%A_%a.out

NMUONS=10000000

TASK=$SLURM_ARRAY_TASK_ID

SEED=$((1 + TASK))

cd $SLURM_SUBMIT_DIR

echo "ANGLE=$ANGLE"
echo "SEED=$SEED"

python3 simulate.py \
    --n $NMUONS \
    --seed $SEED \
    --detector-angle $ANGLE

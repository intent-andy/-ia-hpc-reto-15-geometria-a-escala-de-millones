#!/bin/bash
#SBATCH --job-name=munra_array
#SBATCH --partition=legacy
#SBATCH --array=1-100              # Crea 100 subtareas independientes (IDs del 1 al 100)
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1          # Cada subtarea corre en 1 núcleo para máxima eficiencia de Weak Scaling
#SBATCH --mem=2G                   # Memoria optimizada por subtarea
#SBATCH --time=00:15:00            # Tiempo suficiente por subtarea
#SBATCH --output=data/results/logs/array_%A_%a.out
#SBATCH --error=data/results/logs/array_%A_%a.err

# Evitar multi-hilo oculto
export OMP_NUM_THREADS=1

# Activar el entorno virtual
source $HOME/envs/hpc103/bin/activate

# Cambiar al directorio del proyecto
cd $SLURM_SUBMIT_DIR

# Crear la carpeta interna para logs si no existe
mkdir -p data/results/logs

# Variables dinámicas del arreglo
MUONS_PER_TASK=10000000            # 10^7 muones por tarea x 100 tareas = 10^9 muones totales
SEED=$SLURM_ARRAY_TASK_ID          # La semilla cambia de forma única en cada subtarea (1, 2, ..., 100)
OUTPUT_FILE="data/results/res_job_${SLURM_ARRAY_JOB_ID}_task_${SEED}.json"

echo "Lanzando subtarea Array ID: $SLURM_ARRAY_TASK_ID en el nodo de cómputo: $SLURMD_NODENAME"

# Ejecutar el script apuntando a la ruta compartida
python3 src/munra_mc.py \
    --n-muons $MUONS_PER_TASK \
    --seed $SEED \
    --output $OUTPUT_FILE

echo "Subtarea $SLURM_ARRAY_TASK_ID completada."

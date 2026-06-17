#!/bin/bash
#SBATCH --job-name=munra_single
#SBATCH --partition=legacy          # Partición asignada en el clúster SCALAC
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1          # Cambia a 2, 4 u 8 para tus pruebas de Strong Scaling
#SBATCH --mem=4G                   # Memoria RAM reservada de seguridad
#SBATCH --time=00:10:00            # Tiempo límite máximo (hh:mm:ss)
#SBATCH --output=slurm-%j.out
#SBATCH --error=slurm-%j.err

# 1. Forzar a que librerías internas (como OpenBLAS/MKL) usen solo los núcleos asignados
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

# 2. Activar tu entorno virtual de Python en el nodo de cómputo
source $HOME/envs/hpc103/bin/activate

# 3. Moverse al directorio raíz del repositorio desde donde se envió el job
cd $SLURM_SUBMIT_DIR

# 4. Definir variables de control
N_MUONS=10000000
SEED=42
OUTPUT_FILE="data/results/res_single_cores_${SLURM_CPUS_PER_TASK}_job_${SLURM_JOB_ID}.json"

echo "=== INICIANDO PRUEBA DE SCALING ==="
echo "Nodo asignado: $SLURMD_NODENAME"
echo "Núcleos reservados: $SLURM_CPUS_PER_TASK"

# 5. Ejecutar la simulación apuntando a la carpeta de salida organizada
python3 src/munra_mc.py \
    --n-muons $N_MUONS \
    --seed $SEED \
    --output $OUTPUT_FILE

echo "=== TRABAJO FINALIZADO CON ÉXITO ==="

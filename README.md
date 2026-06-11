---
# 🔬 Reto 15: Geometría a escala de millones (MuNRA)

## 👥 Autores y Afiliaciones
* **Neptali Stalin Gil Martorelli** — *Universidad de los Andes (ULA)*
* **Cristian Salvador Usca Cargua**
* **Andrés Santiago Caña Blanca**
* **Jorge Fabricio Gallegos Maldonado**

**Módulo:** RETO 15: HPC — Geometría a escala de millones: aceptancia del MuNRA>
simulación, paralelización y scaling en cluster.

**Curso:** IA-HPC | EL-BONGÓ physics AI-HPC Cohorte 2026-1

**Responsables:** Oscar Carrillo (HPC); Mario Rafael Ruiz V. (HPC); Jhann Reyes

## 🎯 Objetivo del Proyecto
Modelado geométrico y simulación Monte Carlo masiva ($\ge 10^9$ muones) del detector MuNRA mediante un esquema *embarrassingly parallel* utilizando SLURM Array Jobs en el clúster SCALAC, analizando métricas de *Strong* y *Weak Scaling*.

## 📂 Estructura del Repositorio
* `src/munra_mc.py`: Script central de simulación física y captura de metadatos (SLURM/Git).
* `slurm/`: Contiene los scripts de lote (`job_single.sh` para escalamiento y `job_array.sh` para producción masiva).
* `analysis/procesar_resultados.py`: Pipeline que consolida los JSONs y calcula la aceptancia integrada con incertidumbre binomial.
* `dashboard/app.py`: Interfaz interactiva en Streamlit para la visualización de resultados y curvas de rendimiento.

## 🚀 Guía de Ejecución rápida

1. **Simulación en el Clúster:** Enviar el arreglo de tareas a SLURM:
   ```bash
   sbatch slurm/job_array.sh

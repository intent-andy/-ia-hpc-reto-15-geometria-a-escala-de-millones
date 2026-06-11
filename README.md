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

---

## 🎯 Objetivo del Proyecto
Este repositorio contiene la solución al **Reto 15 del programa EL BONGÓ (HPC-2026)**. El objetivo es modelar la geometría real del detector de muones **MuNRA**, implementando una simulación Monte Carlo masiva ($\ge 10^9$ muones generados) bajo una distribución angular $\cos^2\theta$. 

La paralelización masiva se ejecuta en el clúster **SCALAC** (servidor `guane`) mediante un esquema *embarrassingly parallel* utilizando SLURM Array Jobs con semillas independientes, garantizando un análisis riguroso de *Strong Scaling* y *Weak Scaling*.

---

## 📂 Estructura del Repositorio
El proyecto está estructurado de forma modular siguiendo las buenas prácticas de software científico:

```text
ia-hpc-reto-15-geometria-a-escala-de-millones/
├── src/
│   └── munra_mc.py                 # Motor de simulación física y captura de metadatos (SLURM/Git)
├── slurm/
│   ├── job_single.sh               # Script de lote para pruebas individuales de Strong Scaling
│   └── job_array.sh                # Script de lote (Array Job 1-100) para simulación masiva (10^9 muones)
├── analysis/
│   └── procesar_resultados.py      # Pipeline de consolidación estadística e incertidumbre binomial
├── dashboard/
│   └── app.py                      # Interfaz interactiva en Streamlit para visualización de curvas y aceptancia
├── data/
│   └── results/                    # Directorio local/remoto para outputs (JSON, CSV, logs de SLURM)
├── requirements.txt                # Archivo de dependencias del entorno para reproducibilidad exactas
└── README.md                       # Documentación principal del proyecto

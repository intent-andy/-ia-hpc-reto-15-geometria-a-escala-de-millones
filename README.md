# 🔬 Reto 15: Geometría a escala de millones (MuNRA)

## 👥 Autores y Afiliaciones
* **Neptali Stalin Gil Martorelli** — *Universidad de los Andes (ULA)*
* **Cristian Salvador Usca Cargua**
* **Andrés Santiago Caña Blanca** - *Universidad Simón Bolívar*
* **Jorge Fabricio Gallegos Maldonado**

**Módulo:** RETO 15: HPC — Geometría a escala de millones: aceptancia del MuNRA - simulación, paralelización y scaling en cluster.  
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

```
---

## 🛠️ Requisitos e Instalación Local

Para garantizar la reproducibilidad del pipeline de análisis y el despliegue del dashboard interactivo en entornos locales o de desarrollo, configure un entorno virtual e instale las dependencias base ejecutando los siguientes comandos en su terminal:

```bash
# 1. Crear y activar el entorno virtual de Python
python3 -m venv .venv
source .venv/bin/activate


# 2. Instalar librerías del ecosistema científico (Streamlit, NumPy, Pandas, Matplotlib)

pip install -r requirements.txt
```
## 🚀 Guía de Ejecución Paso a Paso

### Paso 1: Micro-Prueba de Integración Local
Antes de realizar el despliegue masivo en el clúster, puede verificar la consistencia del flujo de datos (*Simulación ➔ JSON*) corriendo muestras pequeñas localmente:
```bash
python3 src/munra_mc.py -n 10000 --seed 1 -o data/results/res_job_test_task_1.json
python3 src/munra_mc.py -n 10000 --seed 2 -o data/results/res_job_test_task_2.json
```
### Paso 2: Despliegue Masivo en el Clúster SCALAC

Transfiera el repositorio al nodo de login de `guane`. Para lanzar la simulación masiva paralela encargada de alcanzar el **gigamuón ($10^9$ muones)** distribuidos en 100 subtareas independientes (10 millones por tarea), ejecute:

```bash
sbatch slurm/job_array.sh
```
Puede monitorear la cola activa y el estado de sus tareas en SLURM usando el comando:

```bash
squeue -u $USER
```
### Paso 3: Pipeline de Post-Procesamiento Estadístico
Una vez que todas las subtareas del Array Job cambien al estado `COMPLETED`, ejecute el script de análisis para unificar los 100 archivos JSON masivos en una matriz de datos consolidada:
```bash
python3 analysis/procesar_resultados.py
```

Este proceso generará de forma automática el archivo compilado data/results/resumen_subtareas_array.csv, calculando la aceptancia geométrica global integrada y su respectiva cota de error binomial.

### Paso 4: Inicialización del Dashboard Interactivo
Para explorar de manera gráfica las curvas de escalamiento computacional (*Speedup* y Eficiencia por núcleos), los metadatos de los nodos físicos del clúster y la aceptancia del detector, encienda la interfaz web local con:
```bash
streamlit run dashboard/main.py
```
## 🔬 Resumen Teórico y Métricas Clave

* **Muestreo Físico:** Se utiliza el método de la **transformación inversa** aplicado sobre la función de distribución acumulada (CDF) de la irradiancia angular de los muones ($p(\theta) = 3\cos^2\theta\sin\theta$), garantizando un muestreo analítico directo, exacto y de alta velocidad computacional sin las ineficiencias inherentes al método de rechazo (*rejection sampling*).
* **Banda de Confianza Estadística:** Debido a que el registro de coincidencias responde a un proceso binario de acierto/fallo (sucesos de Bernoulli), la incertidumbre estadística ($\sigma_G$) sobre la aceptancia geométrica integrada ($G = p \cdot A_{gen}$) se calcula formalmente a partir de la varianza binomial:
$$\sigma_p = \sqrt{\frac{p(1 - p)}{N}}$$
* **Trazabilidad HPC:** Para cumplir con los estrictos requisitos de reproducibilidad, cada archivo de salida `.json` liga dinámicamente el `JOB_ID`, el ID del nodo físico asignado por SLURM y el *commit hash* activo de Git al momento del cálculo.






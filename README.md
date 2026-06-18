# Reto 15: Geometría a escala de millones (MuNRA)

## Autores y Afiliaciones
* **Neptali Stalin Gil Martorelli** — *Universidad de los Andes (ULA)*
* **Cristian Salvador Usca Cargua** — *Escuela Superior Politécnica de Chimborazo*
* **Andrés Santiago Caña Blanca** — *Universidad Simón Bolívar*
* **Jorge Fabricio Gallegos Maldonado** — *Escuela Superior Politécnica de Chimborazo*

**RETO 15**: HPC — Geometría a escala de millones: aceptancia del MuNRA - simulación, paralelización y scaling en cluster.  
**Responsables:** Oscar Carrillo (HPC); Mario Rafael Ruiz V. (HPC); Jhann Reyes  

---

## Objetivo del Proyecto
El objetivo es modelar la geometría real del detector de muones **MuNRA**, implementando una simulación Monte Carlo masiva ($\ge 10^9$ muones generados) bajo una distribución angular $\cos^2\theta$. 

La paralelización masiva se ejecuta en el clúster **SCALAC** (servidor `guane`) mediante un esquema *embarrassingly parallel* utilizando SLURM Array Jobs con semillas independientes, garantizando un análisis riguroso de *Strong Scaling* y *Weak Scaling*.

---

## Estructura del Repositorio
El proyecto está estructurado de forma modular siguiendo las buenas prácticas de software científico:

```text
ia-hpc-reto-15-geometria-a-escala-de-millones/
 ├── dashboard/                     # Código fuente del dashboard interactivo (Streamlit)
 ├── Two detector - No tilt/        # Variante 1: Geometría fija (transformación inversa)
 │    ├── analysis/                 # Pipelines de consolidación estadística
 │    ├── data/results/             # Salidas JSON y CSV consolidados
 │    ├── slurm/                    # Scripts de encolamiento (sbatch)
 │    └── src/                      # Código fuente del motor Monte Carlo
 └── Two detector - Tilted/         # Variante 2: Barrido angular (aceptación y rechazo)
      ├── geometry.py               # Motor espacial 3D
      ├── simulate.py               # Código fuente del motor Monte Carlo
      ├── merge_*.py                # Scripts de agregación de resultados distribuidos
      ├── results/                  # Salidas crudas y procesadas del barrido
      ├── scaling/                  # Resultados de rendimiento y escalabilidad HPC
      └── slurm/                    # Launchers y scripts de SLURM Array

```

---

## Requisitos e Instalación Local

Para ejecutar localmente, cree un entorno virtual e instale las dependencias. Use el bloque que corresponda a su sistema:

Windows (cmd):

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

```

---

## Guía de Ejecución Paso a Paso

Para evitar errores de rutas, es indispensable ejecutar los comandos desde el interior de la carpeta de la variante correspondiente.

### A. Variante Fija (`Two detector - No tilt`)

Primero, ingrese a la carpeta de la variante:

```bash
cd "Two detector - No tilt"

```

1. **Micro-prueba local:**
```bash
python3 src/munra_mc.py -n 10000 --seed 1 -o data/results/res_job_test_task_1.json

```

2. **En el clúster (SLURM):**
```bash
sbatch slurm/job_array.sh   # Array job para simulación masiva
sbatch slurm/job_single.sh  # Prueba individual de scaling

```

3. **Post-procesamiento:** Consolidar todos los JSON generados en un solo CSV para el Dashboard:

```bash
python3 analysis/procesar_resultados.py

```

*Regrese a la raíz antes de pasar a la siguiente etapa:* `cd ..`

### B. Variante con Inclinación (`Two detector - Tilted`)

Ingrese a la carpeta de la variante inclinada:

```bash
cd "Two detector - Tilted"

```

1. **Micro-prueba local:**

```bash
python3 simulate.py --n 10000 --seed 1 --detector-angle 5 --output-dir results --tag local_test

```

2. **En el clúster (SLURM):** Utilice los scripts en bash para disparar los trabajos iterativos.

```bash
sbatch slurm/launcher_angles.sh   # Lanza los SLURM Arrays para barrido angular (5° a 90°)
sbatch slurm/launcher_scaling.sh  # Lanza las pruebas de Weak/Strong Scaling

```

3. **Consolidación de Datos:** Una vez que el clúster finalice todos los trabajos, unifique los resultados:

```bash
python3 merge_results.py    # Genera estadísticas agrupadas por ángulo
python3 merge_angles.py     # Unifica los datos crudos para el visor interactivo
python3 merge_scaling.py    # Consolida métricas de rendimiento HPC

```

*Regrese a la raíz:* `cd ..`

### C. Ejecución del Dashboard

Independientemente de los experimentos que haya corrido, el dashboard se levanta **siempre desde la raíz del repositorio**:

```bash
streamlit run dashboard/main.py

```

---

## Resumen Teórico y Métricas Clave

El funcionamiento y análisis de los experimentos en este repositorio se fundamenta en dos enfoques de simulación Monte Carlo (con y sin inclinación), permitiendo evaluar tanto la complejidad geométrica del detector MuNRA como la eficiencia de los algoritmos implementados:

### 1. Muestreo Físico y Estrategias Algorítmicas

Para simular el flujo de muones cósmicos, ambos modelos parten de una función de densidad de probabilidad (PDF) para el ángulo cenital dada por $p(\theta) = 3\cos^2\theta\sin\theta$ en el intervalo $\theta \in [0, \pi/2]$.

* **Variante Sin Inclinación (`No tilt`):** Implementa el método de la **transformación inversa analítica**. El ángulo se calcula de forma directa mediante $\theta = \arccos((1 - u)^{1/3})$, optimizando drásticamente el rendimiento en el clúster.
* **Variante Con Inclinación (`Tilted`):** Implementa el muestreo angular mediante la técnica de **aceptación y rechazo** (*rejection sampling*).
* **Ángulo Azimutal:** En ambas variantes, la dirección azimutal se genera homogéneamente mediante $\phi \sim U(0, 2\pi)$.

### 2. Modelado Geométrico y Clasificación de Eventos

* **Geometría Fija:** Los planos se modelan paralelos. Las intersecciones se resuelven de forma puramente algebraica proyectando las trayectorias sobre un área de generación $A_{gen}$ extendida ($4 \cdot d$).
* **Geometría Rotada:** La placa inferior se traslada y rota dinámicamente según un ángulo $\alpha$. La simulación interactúa con un modelo espacial 3D (`geometry.py`) para calcular intersecciones volumétricas reales que consideran el grosor de las placas. El destino del muón se clasifica en 4 estados: `coinc` (atraviesa ambas), `top_only` (solo la superior), `bottom_only` (solo la inferior) o `miss` (falla).

### 3. Aceptancia Geométrica e Incertidumbre Estadística

* **Aceptancia ($G$):** $G = p \cdot A_{gen}$, donde $p = N_{coinc} / N_{total}$.
* **Incertidumbre Binomial:** Al ser un suceso de Bernoulli, la barra de error absoluto responde a la estadística binomial:

$$\sigma_p = \sqrt{\frac{p(1 - p)}{N_{total}}}$$



### 4. Métricas de Rendimiento HPC (Scaling)

Se extraen del entorno `guane` las siguientes métricas de rendimiento paralelo:

* **Throughput:** Velocidad neta expresada en muones por segundo ($\mu/s$).
* **Speedup ($S$):** Ganancia de velocidad ($S = T_1 / T_N$).
* **Eficiencia Paralela ($E$):** Aprovechamiento real del clúster frente al escenario lineal: $E = (S / N) \times 100$.

### 5. Trazabilidad de Entorno y Reproducibilidad

Todos los resultados generados empaquetan dinámicamente metadatos estrictos:

1. El **`SLURM_JOB_ID`** y `SLURM_ARRAY_TASK_ID`.
2. El identificador del nodo físico (`SLURMD_NODENAME`).
3. El **Commit Hash** de Git, vinculando los datos numéricos con la versión exacta del algoritmo que los produjo.
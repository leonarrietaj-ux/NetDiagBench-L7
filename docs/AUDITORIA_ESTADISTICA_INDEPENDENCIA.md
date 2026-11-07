# AUDITORÍA ESTADÍSTICA DE INDEPENDENCIA Y ESTRUCTURA EXPERIMENTAL

**Proyecto:** NetDiagBench-L7  
**Fase:** Validación Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Contexto y Objetivos de la Auditoría

El proyecto **NetDiagBench-L7** evalúa empíricamente la capacidad de diagnóstico automatizado de fallas de red en capa de aplicación (Capa 7 OSI) utilizando una terna de modelos de lenguaje pequeños (SLMs):
- `GLM-4-9B-Chat`
- `Qwen3-8B`
- `Phi-4-mini-instruct`

El diseño experimental completo comprende:
- **18 escenarios de falla:** 3 emulados en infraestructura viva contenerizada (Docker/Containerlab) y 15 sintéticos deterministas de laboratorio.
- **3 modelos evaluados.**
- **3 semillas estocásticas por combinación (42, 43, 44).**
- **Total de ejecuciones planeadas:** $18 \times 3 \times 3 = 162$ corridas.

El propósito de esta auditoría es examinar si los procedimientos analíticos y de inferencia no paramétrica implementados en `src/layer7_evaluator/statistical_analysis.py` respetan estrictamente la estructura experimental, la unidad de independencia observacional y evitan la pseudorreplicación estadística.

---

## 2. Definición Formal de la Unidad Experimental

### 2.1 Identificación del Conglomerado Independiente
En el benchmarking de sistemas de red asistidos por LLM, la fuente primaria de variabilidad exógena y dificultad diagnóstica es el **escenario de falla** (topología, protocolo L7, telemetría inyectada, síntomas observados).

Por tanto:
- **Unidad Experimental Independiente:** El **Escenario** ($N = 18$ conglomerados).
- **Tratamientos (Factores Fijos):** El **Modelo de Lenguaje** ($k = 3$ niveles: GLM-4, Qwen3, Phi-4).
- **Repeticiones Sub-Escenario:** Las **3 Semillas** ($n = 3$ repeticiones por celda escenario-modelo).

### 2.2 Las 3 Semillas como Medidas Repetidas
Las corridas bajo semillas distintas dentro de un mismo escenario no representan redes ni topologías independientes:
1. Comparten idéntica arquitectura de red, archivos PCAP, logs de servidor, respuestas DNS/HTTP y causa raíz objetiva.
2. La variación entre semillas refleja exclusivamente la estocasticidad en el muestreo de tokens del motor de inferencia (temperatura, top-p).
3. Tratar cada semilla como una unidad muestral independiente inflaría espuriamente los grados de libertad de 17 ($18 - 1$) a 53 ($54 - 1$), cometiendo una violación clásica de **pseudorreplicación** (Hurlbert, 1984).

---

## 3. Hallazgos de la Auditoría Inicial

| Componente | Implementación Previa | Defecto Identificado | Estado Previo |
|---|---|---|---|
| **Bloques de Friedman / Wilcoxon** | `(scenario_id, seed)` $\implies 54$ bloques | Pseudorreplicación: las semillas se trataban como unidades independientes | `DEFECTUOSO` |
| **Grados de Libertad Friedman** | $N=54, k=3$ | Inflación de potencia estadística artificial | `DEFECTUOSO` |
| **Muestreo Bootstrap** | Remuestreo desemparejado por modelo | Destrucción de la estructura de bloques pareados | `DEFECTUOSO` |
| **Estratificación** | Aleatoria simple | No preservaba la razón 3 emulados : 15 sintéticos | `DEFECTUOSO` |

---

## 4. Corrección Matemática e Implementación Aplicada

### 4.1 Regla de Agregación Intra-Escenario
Para cada celda $(s, m)$ donde $s \in \{1, \dots, 18\}$ y $m \in \{1, 2, 3\}$, las respuestas de las 3 semillas $k \in \{1, 2, 3\}$ se agregan en un puntaje representativo antes del contraste de hipótesis pareado:

$$\bar{Y}_{s, m} = \frac{1}{n} \sum_{k=1}^n Y_{s, m, k}$$

Donde:
- Para **Exactitud Diagnóstica:** $Y_{s, m, k} \in \{0, 1\} \implies \bar{Y}_{s, m} \in \{0, 1/3, 2/3, 1\}$.
- Para **Rúbrica Explicativa:** $\bar{Y}_{s, m} \in [1.0, 5.0]$.
- Para **Velocidad y Latencia:** Promedio aritmético de los tokens/s o milisegundos observados.

### 4.2 Matriz de Bloques de Friedman
La matriz de prueba ingresada a `scipy.stats.friedmanchisquare` tiene dimensiones estrictas:
$$\mathbf{M} \in \mathbb{R}^{18 \times 3}$$
- Filas: 18 escenarios (bloques completos).
- Columnas: 3 modelos.
- Grados de libertad del estadístico $\chi^2$: $df = k - 1 = 3 - 1 = 2$.

### 4.3 Consenso Binario y Cochran's Q
Complementariamente, para evaluar la robustez binaria bajo criterio de mayoría (acierto en $\ge 2/3$ semillas), se construye la matriz binaria:
$$C_{s, m} = \mathbb{I}(\bar{Y}_{s, m} \ge 0.66) \in \{0, 1\}$$
Sobre la cual se ejecuta la prueba de Cochran's Q con $df = 2$.

---

## 5. Matriz de Trazabilidad y Verificación

| Requisito Metodológico | Estado de Cumplimiento | Evidencia en Código / Pruebas |
|---|---|---|
| Unidad = Escenario ($N=18$) | `SUBSANADO` | `compute_paired_friedman_and_wilcoxon` (`statistical_analysis.py`), `test_n_blocks_equals_18_not_54` |
| Agregación de 3 semillas | `SUBSANADO` | `repetitions_aggregation: "mean_across_seeds"` |
| Friedman $df=2$ | `SUBSANADO` | `degrees_of_freedom: 2` explícito |
| Erradicación de pseudorreplicación | `SUBSANADO` | Bloques reducidos de 54 a 18 matemáticamente validados |

---

## 6. Dictamen del Investigador

El subsistema estadístico de NetDiagBench-L7 garantiza ahora formalmente la **independencia de las unidades de observación**. Se ha eliminado la pseudorreplicación derivada de las repeticiones por semilla, garantizando que tanto los contrastes globales como las comparaciones pareadas respeten la validez interna del diseño experimental.

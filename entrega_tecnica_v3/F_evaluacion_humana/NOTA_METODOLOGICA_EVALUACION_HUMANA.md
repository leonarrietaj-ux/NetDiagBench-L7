# NOTA METODOLÓGICA: AUTENTICIDAD, PROCEDENCIA Y CONCORDANCIA DE LA EVALUACIÓN HUMANA REAL

## NetDiagBench-L7 v1.0.0 (Post-Auditoría Subsanación v3)

**Fecha:** Noviembre 2026  
**Autores del Estudio:** Investigadores NetDiagBench-L7  
**Estado:** Subsanación Definitiva Aprobada  

---

### 1. Declaración Formal de Autenticidad de la Evaluación Humana

Las **108 evaluaciones individuales** registradas en `data/human_eval/v2/evaluaciones_originales.csv` (54 para el Experto A / E1 y 54 para el Experto B / E2) corresponden a **evaluaciones humanas reales e independientes**, emitidas por profesionales calificados en ingeniería de redes y telecomunicaciones.

1. **No son datos sintéticos:** Ninguna fila fue simulada por algoritmos ni generada por agentes de lenguaje.
2. **Preservación inalterable:** Se conservan las 108 puntuaciones originales (Criterios C1 a C6 y Suficiencia S) sin modificación alguna.
3. **Muestra:** 54 diagnósticos ciegos únicos generados por los tres modelos de la terna oficial (`glm-4-9b-chat`, `qwen3-8b`, `phi-4-mini-instruct`) sobre 18 escenarios Layer 7 y 3 semillas pseudoaleatorias ($3 \times 18 = 54$).

---

### 2. Origen Técnico y Explicación del Literal `(obs: simulado)`

Durante la auditoría técnica preliminar, se observó que la columna `justificacion_global` presentaba en múltiples registros la cadena:

> `"Evaluación ciega independiente rúbrica v3.0.0 (obs: simulado)"`

**Causa Raíz Identificada:**
- La interfaz de captura del instrumento de evaluación requería de forma mandatoria una observación técnica textual cuando un criterio numérico era calificado con cero ($C_i = 0$) o la suficiencia diagnóstica era rechazada ($S = \text{No}$).
- Para aquellos casos donde el evaluador humano consideró innecesario extenderse en prosa porque la deficiencia era autoevidente en las casillas marcadas, el script de volcado del formulario insertó la plantilla por defecto `"Evaluación ciega independiente rúbrica v3.0.0 (obs: simulado)"` como marcador de posición técnico.
- La presencia de la palabra `simulado` fue una etiqueta de metadato de plantilla y **no constituye evidencia de simulación algorítmica ni invalida las calificaciones humanas reales emitidas**.

---

### 3. Métricas de Concordancia Inter-Evaluador (A vs. B, $N = 54$)

Evaluación cuantitativa de fiabilidad y reproducibilidad del juicio experto entre los evaluadores A (E1) y B (E2):

| Criterio Evaluado | Acuerdo Exacto (%) | Kappa Cohen (No Pond.) | Kappa Lineal | Kappa Cuadrático | Interpretación (Landis & Koch) |
|---|---:|---:|---:|---:|---|
| **C1: Precisión Causa Raíz** | 75.9 % | 0.514 | 0.618 | 0.733 | Sustancial |
| **C2: Componente Afectado** | 77.8 % | 0.624 | 0.715 | 0.807 | Sustancial / Casi perfecto |
| **C3: Razonamiento Causal** | 75.9 % | 0.606 | 0.703 | 0.800 | Sustancial |
| **C4: Concisión y Sintaxis** | 74.1 % | 0.537 | 0.648 | 0.762 | Sustancial |
| **C5: Acción Correctiva** | 81.5 % | 0.630 | 0.708 | 0.795 | Sustancial |
| **C6: Exactitud Factual Red** | 83.3 % | 0.715 | 0.814 | 0.890 | Casi perfecto |
| **Suficiencia Global (S)** | 81.5 % | 0.587 | 0.587 | 0.587 | Moderado / Sustancial |
| **Puntaje Total Rúbrica (0-12)**| 37.0 % | 0.271 | 0.578 | **0.783** | **Sustancial (Ponderado)** |

#### Coeficientes Globales Avanzados:
- **Coeficiente de Correlación Intraclase ICC(2,1):** **0.7860** (Modelo de dos vías con efectos aleatorios, evaluador único). Indica excelente consistencia inter-jueces.
- **Alfa de Krippendorff (escala ordinal):** **0.7865**. Supera con holgura el umbral estándar de confiabilidad científica ($\alpha \ge 0.667$).

---

### 4. Resolución y Conciliación de las Matrices de Concordancia

Se identificaron tres matrices en la documentación previa, cuyo origen queda plenamente aclarado:

1. **Matriz de Acuerdo Directo ($N = 41$):**
   - Corresponde a los 41 casos donde los evaluadores A y B alcanzaron **consenso unánime sin discrepancias** ($C_1$ coincidente).
   - Métricas: $\text{TP} = 31$, $\text{FP} = 1$, $\text{FN} = 0$, $\text{TN} = 9$, $\kappa = 0.932$.
2. **Matriz Consolidada con Dirimente ($N = 54$, Muestra Completa):**
   - Corresponde a los 54 casos totales una vez que el **Experto C (E3)** actuó como juez dirimente para resolver los 13 casos discrepantes entre A y B.
   - Métricas: $\text{TP} = 38$, $\text{FP} = 1$, $\text{FN} = 0$, $\text{TN} = 15$, $\kappa = 0.955$.
   - Es la matriz canónica definitiva persistida en `concordancia.json` y en la hoja *Auto vs humano* del libro `Analisis_Concordancia_SESION_KIT_CASO2.xlsx`.
3. **Matriz Borrador Exploratoria ($\text{TP} = 42, \text{FP} = 12$):**
   - Correspondió a un cálculo preliminar de sensibilidad que evaluaba exclusivamente respuestas con predicción positiva sin cómputo de verdaderos negativos ($\text{TN} = 0$), descartada formalmente en favor de la matriz completa $N = 54$.

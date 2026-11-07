# VALIDACIÓN ESTADÍSTICA FINAL — NetDiagBench-L7

**Proyecto:** NetDiagBench-L7 — Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama:** `audit-fixes-v5`  
**Estado:** **SUBSANADO**

---

## 1. EVALUACIÓN DIAGNÓSTICA MULTICLASE SIN FUGA DE INFORMACIÓN

En versiones preliminares del proyecto existía el riesgo metodológico de reconstruir predicciones a partir de indicadores de acierto precalculados (`partial_match_score`), lo cual constituía fuga de información (data leakage).

En la arquitectura actual (`src/layer7_evaluator/statistical_analysis.py`):
1. **Extracción Aislada (`fault_class_predicted`):**
   El diagnóstico del modelo se extrae exclusivamente del texto libre emitido por el LLM (`model_diagnosis_text`), analizándolo mediante un parser determinista contra las 18 clases canónicas de falla.
2. **Uso Exclusivo Post-Inferencia del Ground Truth:**
   La causa raíz esperada solo interviene como etiqueta de referencia (`y_true`) en el momento exacto del cálculo métrico con la biblioteca estándar `scikit-learn` (`sklearn.metrics`).
3. **Tratamiento Riguroso de Casos `UNKNOWN`:**
   Si la respuesta del modelo es ambigua, evasiva o no identificable dentro del catálogo, se clasifica como `UNKNOWN`. Esta etiqueta se mantiene en los registros, se grafica en la matriz de confusión y se penaliza como un error de clasificación estricto (falso negativo para la clase real).

$$\text{F1 Macro} = \frac{1}{K} \sum_{k=1}^{K} \text{F1}_k = \frac{1}{K} \sum_{k=1}^{K} \frac{2 \cdot P_k \cdot R_k}{P_k + R_k}$$

Donde $K=18$ representa las 18 clases canónicas evaluadas.

---

## 2. BOOTSTRAP PERCENTIL PAREADO POR CONGLOMERADOS

Dada la estructura experimental donde los modelos evalúan los mismos 18 escenarios bajo 3 semillas aleatorias, las observaciones no son independientes e idénticamente distribuidas (i.i.d.). Para no subestimar la varianza ni violar los supuestos de independencia, se implementó el **Bootstrap Percentil Pareado por Conglomerados (Cluster Bootstrap)**:

- **Unidad de Conglomerado (Cluster):** El escenario de red ($N=18$ clusters).
- **Estructura Pareada:** Al remuestrear un cluster con reemplazo, se seleccionan simultáneamente las corridas de los 3 modelos para ese escenario, preservando la correlación intra-escenario.
- **Réplicas Bootstrap:** $B = 1{,}000$ réplicas deterministas con semilla fija `seed = 42`.
- **Intervalo de Confianza (IC 95%):** Percentiles 2.5% y 97.5% de la distribución bootstrap resultante.
- **Denominación Metodológica:** Se eliminó de manera estricta y definitiva la etiqueta errónea "BCa" (Bias-Corrected and Accelerated), adoptando la designación exacta de **Bootstrap Percentil por Conglomerados**.

---

## 3. PRUEBAS NO PARAMÉTRICAS Y CONTROL DE ERROR FAMILIAR

Para comparar las distribuciones de desempeño entre los tres modelos evaluados:
1. **Prueba Global de Friedman Pareada:**
   Compara los rangos de los modelos a través de los escenarios evaluados.
2. **Pruebas Post-hoc de Wilcoxon Signed-Rank:**
   Comparaciones por pares (Qwen vs GLM, Qwen vs Phi, GLM vs Phi).
3. **Corrección de Holm-Bonferroni:**
   Ajusta los niveles de significancia para controlar la tasa de error por familia (FWER) ante múltiples comparaciones.
4. **Formato Tipográfico Estándar de Valores $p$:**
   Se prohíbe el uso de $p = 0.000$. Todo valor menor a la resolución estándar se reporta como $p < 0.001$.

---

## 4. FORMALIZACIÓN DEL PUNTAJE COMPUESTO 40/20/20/20

El cálculo del puntaje compuesto se centralizó en el módulo `src/layer7_evaluator/composite_score.py`:

$$S = 0.40 \cdot A + 0.20 \cdot R + 0.20 \cdot V + 0.20 \cdot M$$

Donde:
- $A$: Exactitud diagnóstica normalizada (0 a 1).
- $R$: Calificación de rúbrica humana normalizada (0 a 1).
- $V$: Velocidad de generación normalizada (tokens/s relativos al benchmark).
- $M$: Eficiencia de memoria VRAM normalizada (GB pico relativos al benchmark).

### Reglas Metodológicas Estrictas:
1. **Umbral Eliminatorio:** Si la exactitud diagnóstica es inferior al 70% ($\text{accuracy} < 0.70$), el modelo se cataloga como `INELIGIBLE_ACCURACY` y queda excluido del ranking competitivo.
2. **Integridad de Pesos ante GPU Integrada:**
   En el equipo de pruebas (AMD Ryzen 3 7320U con AMD Radeon 610M iGPU), la VRAM no posee un sensor de memoria dedicada GDDR independiente. El sistema:
   - Asigna formalmente el estado `PENDING_VRAM_MEASUREMENT`.
   - Establece `puntaje_compuesto = None`.
   - Reporta un `subtotal_parcial_sin_vram` ($0.40 \cdot A + 0.20 \cdot R + 0.20 \cdot V$).
   - **Prohíbe terminantemente redistribuir el 20% de VRAM** entre las otras métricas.

---

## 5. VALIDACIÓN MEDIANTE SUITE DE PRUEBAS AUTOMATIZADAS

La consistencia estadística y la ausencia de fuga de información fueron comprobadas mediante:
- `tests/test_f1_all_groups.py`: 23 pruebas de clasificación, matrices de confusión y manejo de clases desconocidas.
- `tests/test_parte2_suite.py`: 21 pruebas de cálculo compuesto, umbrales y Bootstrap.

**Estado:** **SUBSANADO**

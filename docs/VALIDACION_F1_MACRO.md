# VALIDACIÓN FORMAL DE F1 MACRO, CATÁLOGO CANÓNICO Y PREVENCIÓN DE FUGA DE INFORMACIÓN

**Proyecto:** NetDiagBench-L7  
**Fase:** Cierre Final de Auditoría Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Definición Formal de F1 Macro

En tareas de diagnóstico de fallas multiclase, la métrica **F1 Macro** es el estándar de evaluación porque otorga el mismo peso a todas las categorías diagnósticas, independientemente de su frecuencia:

$$\text{F1}_{\text{macro}} = \frac{1}{K} \sum_{c=1}^K \text{F1}_c$$
donde:
$$\text{F1}_c = \begin{cases} 
\frac{2 \cdot \text{Precisión}_c \cdot \text{Exhaustividad}_c}{\text{Precisión}_c + \text{Exhaustividad}_c} = \frac{2 \, \text{TP}_c}{2 \, \text{TP}_c + \text{FP}_c + \text{FN}_c} & \text{si } \text{TP}_c + \text{FP}_c + \text{FN}_c > 0 \\
0.0 & \text{en caso de indeterminación (zero\_division = 0)}
\end{cases}$$
con $K$ evaluado sobre el soporte normativo canónico.

---

## 2. Catálogo Normativo de las 18 Clases Canónicas

El espacio de clases diagnósticas está estrictamente delimitado por el catálogo oficial `configs/evaluator_concepts.yaml`. No se admiten clases ad-hoc ni variaciones taxonómicas arbitrarias:

| N° | Categoría / Familia | Clase Canónica Oficial | Escenario Asociado |
|:---:|:---|:---|:---|
| 1 | DNS | `DELEGATION_ERROR` | `DNS-DEL-01` |
| 2 | DNS | `NXDOMAIN` | `DNS-NXD-01` |
| 3 | DNS | `DNS_REFUSED` | `DNS-REF-01` |
| 4 | DNS | `SERVFAIL` | `DNS-SRV-01` *(Emulado)* |
| 5 | DNS | `DNS_TRUNCATED_EDNS` | `DNS-TRUNC-01` |
| 6 | HTTP | `HTTP_403_FORBIDDEN` | `HTTP-403-01` |
| 7 | HTTP | `HTTP_429_RATE_LIMITED` | `HTTP-429-01` |
| 8 | HTTP | `HTTP_500_INTERNAL` | `HTTP-500-01` |
| 9 | HTTP | `HTTP_502_BAD_GATEWAY` | `HTTP-502-01` *(Emulado)* |
| 10 | HTTP | `HTTP_503_SERVICE_UNAVAILABLE` | `HTTP-503-01` |
| 11 | HTTP | `HTTP_504_GATEWAY_TIMEOUT` | `HTTP-504-01` |
| 12 | HTTP | `CONNECTION_POOL_EXHAUSTED` | `HTTP-POOL-01` |
| 13 | HTTP | `ORIGIN_DOWN` | `HTTP-ORIGIN-01` |
| 14 | Infraestructura | `NETWORK_LATENCY_TC` | `NET-LAT-01` |
| 15 | TLS / Cripto | `TLS_EXPIRED_CERT` | `TLS-EXP-01` *(Emulado)* |
| 16 | TLS / Cripto | `TLS_CHAIN_INVALID` | `TLS-CHN-01` |
| 17 | TLS / Cripto | `TLS_CIPHER_MISMATCH` | `TLS-CIPH-01` |
| 18 | TLS / Cripto | `TLS_SNI_MISMATCH` | `TLS-SNI-01` |

---

## 3. Tratamiento, Penalización y Representación de `UNKNOWN`

Cuando un modelo emite una respuesta diagnóstica evasiva, vacía o con alucinaciones que no corresponden a ningún concepto normativo, el analizador `parse_fault_class_predicted` asigna deterministamente la clase:
$$\hat{y} = \text{"UNKNOWN"}$$

### 3.1 Mecanismo Matemático de Penalización
1. **La clase `UNKNOWN` NO forma parte de las 18 clases canónicas evaluadas.**
2. Para el escenario con etiqueta verdadera $y_i = C_k$:
   - La predicción $\hat{y}_i = \text{"UNKNOWN"}$ genera:
     $$\text{TP}_{C_k} = 0, \quad \text{FN}_{C_k} = 1$$
   - Por tanto, la exhaustividad ($\text{Recall}_{C_k}$) y el $\text{F1}_{C_k}$ para esa clase caen a $0.0$.
3. **No Dilución del Denominador:** `UNKNOWN` no se agrega como una 19ª clase en el promedio macro, evitando inflar o distorsionar artificialmente el denominador $K$.
4. **Verificación en Pruebas Unitarias:**
   - Si un modelo acierta 9 de las 18 clases y predice `UNKNOWN` en las otras 9, su F1 Macro resultante es exactamente **0.5000** (`assert m_deg["f1_macro"] == 0.50`).

### 3.2 Representación en Matriz de Confusión Diagnóstica
Para garantizar la trazabilidad operacional de los diagnósticos indeterminados sin alterar el cálculo matemático de F1 Macro, `compute_classification_metrics` genera dos estructuras complementarias:
1. **`confusion_matrix`:** Matriz multicriterio sobre las clases evaluadas (`labels`), preservando compatibilidad estricta.
2. **`confusion_matrix_diagnostic`:** Matriz extendida con las 18 clases canónicas más la **columna de predicción explícita `UNKNOWN`** cuando existan respuestas no clasificadas. Cada celda $(i, \text{"UNKNOWN"})$ representa cuántas veces la falla $C_i$ derivó en diagnóstico fallido/indeterminado.
3. **`unknown_predictions_count`:** Contador consolidado de predicciones indeterminadas.
4. **`error_report`:** Informe desglosado de discrepancias diagnósticas y total de errores.

---

## 4. Preservación Asintótica de F1 Macro en Remuestreo Bootstrap

En un remuestreo bootstrap con reemplazo sobre 18 conglomerados, en promedio solo $\approx 63.2\%$ de las clases únicas ($1 - 1/e \approx 11.4$ clases) aparecen en la muestra extraída $\mathcal{S}^{(b)}$.
Si se evaluaran rígidamente las 18 clases fijando `labels=canonical_labels` con `zero_division=0`:
- Las clases omitidas por mero azar del remuestreo tendrían $\text{TP} = 0, \text{FP} = 0, \text{FN} = 0$, asignándoles espuriamente $\text{F1} = 0.0$.
- **Efecto de Distorsión:** Un modelo con 100% de acierto obtendría un F1 Macro promedio en bootstrap de apenas **0.6467** (sesgo negativo artificial de $35.3\%$).

### 4.1 Solución Matemática Implementada
Para cada réplica bootstrap $b$, el conjunto de clases a evaluar se define dinámicamente como:
$$\mathcal{C}^{(b)} = \{ c \in \mathcal{C}_{\text{canónicas}} \mid c \in \mathbf{y}_{\text{true}}^{(b)} \lor c \in \mathbf{y}_{\text{pred}}^{(b)} \}$$
- Se evalúan con precisión y exhaustividad todas las clases verdaderamente presentes en la muestra o falsamente predichas por el modelo (penalizando todo falso positivo y todo falso negativo).
- El modelo perfecto obtiene un promedio bootstrap de **1.0000** (sin sesgo).
- El modelo con 1 error `UNKNOWN` pasa de F1 nominal $17/18 = 0.9444$ a promedio bootstrap de **0.9427** (convergencia empírica exacta).

---

## 5. Prevención Rigurosa de Fuga de Información (Zero Data Leakage)

**Reglas de Inferencia en Código (`statistical_analysis.py`):**
1. La función `parse_fault_class_predicted` recibe **únicamente el texto generado por el LLM** (`model_diagnosis_text`, `root_cause` o `response`).
2. Se analiza semánticamente mediante matching de conceptos del catálogo (`cause_groups`, `cause_concepts`, `neighbor_concepts`).
3. En caso de ausencia de coincidencia, se retorna estrictamente `"UNKNOWN"`.
4. El pipeline de evaluación nunca pasa la etiqueta verdadera ni metadatos del ground truth al extractor de diagnóstico.

---

## 6. Matriz de Conformidad y Estado de Auditoría

| Requisito Metodológico | Estado | Evidencia |
|---|---|---|
| F1 Macro estándar scikit-learn | `SUBSANADO` | `f1_score(..., average='macro', zero_division=0)` |
| 18 clases canónicas normativas | `SUBSANADO` | `load_evaluator_concepts()["classes"]` |
| Penalización severa de `UNKNOWN` | `SUBSANADO` | `TestF1MacroCanonicalAndUnknownPenalty` en `test_statistical_subsystem.py` |
| Matriz diagnóstica con categoría `UNKNOWN` | `SUBSANADO` | `confusion_matrix_diagnostic` en `compute_classification_metrics` |
| Contador explícito y reporte de errores | `SUBSANADO` | `unknown_predictions_count` y `error_report` |
| Remuestreo bootstrap no sesgado | `SUBSANADO` | Clases evaluadas restringidas a soporte muestral $\mathcal{C}^{(b)}$ |
| Cero fuga de información | `SUBSANADO` | Extracción basada exclusivamente en texto generado por el modelo |

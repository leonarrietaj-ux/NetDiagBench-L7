# VALIDACIÓN FORMAL DE PRUEBAS NO PARAMÉTRICAS: FRIEDMAN, WILCOXON Y COCHRAN Q

**Proyecto:** NetDiagBench-L7  
**Fase:** Validación Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Justificación del Enfoque No Paramétrico

La evaluación comparativa de modelos de lenguaje en tareas de diagnóstico de red presenta particularidades métricas que invalidan los supuestos clásicos de normalidad (ANOVA):
1. **Asimetría y Discreción:** Las variables de acierto diagnóstico son binarias o proporciones discretas $\{0, 1/3, 2/3, 1\}$.
2. **Distribución No Gaussiana de Latencias y Rúbricas:** Colas pesadas y efectos de techo/piso.
3. **Diseño de Medidas Repetidas en Bloques:** Cada escenario es evaluado por todos los modelos (observaciones pareadas).

Por tanto, el estándar formal para la comparación múltiple de algoritmos sobre múltiples conjuntos de datos (Demsar, 2006) exige contrastes no paramétricos pareados: **Prueba de Friedman** para el contraste omnibus global y **Pruebas de Wilcoxon con Signos** con ajuste de **Holm-Bonferroni** para el análisis post-hoc por pares.

---

## 2. Prueba Global de Friedman ($df = 2$)

### 2.1 Estructura de la Matriz de Datos
La prueba se aplica sobre la matriz $\mathbf{M} \in \mathbb{R}^{18 \times 3}$:
- **Filas (Bloques):** 18 escenarios de red L7 ($N = 18$).
- **Columnas (Tratamientos):** 3 modelos de lenguaje ($k = 3$: GLM-4-9B-Chat, Qwen3-8B, Phi-4-mini-instruct).
- **Entrada $M_{s, m}$:** Rendimiento promedio del modelo $m$ en el escenario $s$ a través de las 3 semillas ($n = 3$):
  $$M_{s, m} = \frac{1}{3} \sum_{k=1}^3 Y_{s, m, k}$$

### 2.2 Estadístico de Prueba y Grados de Libertad
Los puntajes se ordenan en rangos por fila $r_{s, m} \in [1, 3]$ (manejando empates mediante rangos medios / midranks).
El estadístico de Friedman se define como:
$$\chi_F^2 = \frac{12 N}{k (k + 1)} \left[ \sum_{m=1}^k \bar{R}_m^2 - \frac{k (k + 1)^2}{4} \right]$$
donde $\bar{R}_m = \frac{1}{N} \sum_{s=1}^N r_{s, m}$.

Bajo la hipótesis nula $H_0$ (todos los modelos tienen igual distribución de rendimiento):
$$\chi_F^2 \sim \chi^2(df = k - 1 = 2)$$

- **Grados de Libertad Verificados:** $df = 2$.
- **Implementación:** `scipy.stats.friedmanchisquare(g1, g2, g3)`.

---

## 3. Pruebas Post-Hoc Pareadas de Wilcoxon y Corrección de Holm-Bonferroni

### 3.1 Contraste Pareado de Rangos con Signo (Wilcoxon Signed-Rank Test)
Para cada uno de los $m_{\text{comp}} = \binom{3}{2} = 3$ pares de modelos:
1. `GLM-4-9B-Chat` vs. `Phi-4-mini-instruct`
2. `Qwen3-8B` vs. `Phi-4-mini-instruct`
3. `GLM-4-9B-Chat` vs. `Qwen3-8B`

Se calculan las diferencias por escenario $D_s = M_{s, m_1} - M_{s, m_2}$ ($s = 1, \dots, 18$).
- Se utiliza `zero_method="pratt"` para incorporar adecuadamente los empates ($D_s = 0$) en el esquema de rangos sin sesgar la significancia hacia los extremos.
- Si todas las diferencias del par son exactamente cero ($D_s = 0 \; \forall s$), el estadístico es $W = 0.0$ y el valor $p = 1.0$.

### 3.2 Corrección Secuencial Escalonada de Holm-Bonferroni
Para controlar la tasa de error por familia (FWER $\le 0.05$) sin el conservadurismo excesivo de Bonferroni clásico:

1. Se ordenan los valores $p$ brutos de menor a mayor:
   $$p_{(1)} \le p_{(2)} \le p_{(3)}$$
2. Se ajustan secuencialmente:
   $$p_{(1)}^{\text{adj}} = \min(1.0, \; 3 \cdot p_{(1)})$$
   $$p_{(2)}^{\text{adj}} = \min(1.0, \; \max(p_{(1)}^{\text{adj}}, \; 2 \cdot p_{(2)}))$$
   $$p_{(3)}^{\text{adj}} = \min(1.0, \; \max(p_{(2)}^{\text{adj}}, \; 1 \cdot p_{(3)}))$$
3. Se garantiza la monotonicidad formal: $p_{(1)}^{\text{adj}} \le p_{(2)}^{\text{adj}} \le p_{(3)}^{\text{adj}}$.

---

## 4. Prueba Complementaria de Cochran's Q para Consenso Binario

Cuando el criterio evaluativo es la resolución confiable de un escenario (definida como acierto en al menos $2$ de las $3$ semillas, acierto por mayoría $\ge 66\%$), las respuestas continuas se reducen a un indicador binario:
$$B_{s, m} = \mathbb{I}(M_{s, m} \ge 0.66) \in \{0, 1\}$$

### 4.1 Estadístico de Cochran's Q ($df = 2$)
Para variables dicotómicas pareadas en $k=3$ tratamientos y $N=18$ bloques:
$$Q = \frac{(k - 1) \left[ k \sum_{j=1}^k T_j^2 - \left( \sum_{j=1}^k T_j \right)^2 \right]}{k \sum_{i=1}^N R_i - \sum_{i=1}^N R_i^2}$$
donde $T_j$ es el número total de escenarios resueltos por el modelo $j$, y $R_i$ es el número de modelos que resolvieron el escenario $i$.

Bajo $H_0$:
$$Q \sim \chi^2(df = 2)$$
El valor $p$ se calcula mediante `scipy.stats.chi2.sf(Q, df=2)`.

### 4.2 Pruebas Post-Hoc de McNemar con Prueba Binomial Exacta
Para las comparaciones binarias por pares, la tabla de contingencia de escenarios discordantes ($b$: modelo 1 acierta y modelo 2 falla; $c$: modelo 1 falla y modelo 2 acierta) se evalúa mediante la prueba binomial exacta bidireccional (`scipy.stats.binomtest(min(b, c), n=b+c, p=0.5)`), ajustada por Holm-Bonferroni.

---

## 5. Matriz de Conformidad y Estado de Auditoría

| Criterio Metodológico | Estado | Implementación / Verificación |
|---|---|---|
| Matriz de 18 bloques ($N=18$) | `SUBSANADO` | `compute_paired_friedman_and_wilcoxon` |
| Agregación de 3 semillas por celda | `SUBSANADO` | `repetitions_aggregation: "mean_across_seeds"` |
| Grados de libertad Friedman $df=2$ | `SUBSANADO` | `degrees_of_freedom: 2` explícito |
| Wilcoxon con `zero_method='pratt'` | `SUBSANADO` | Manejo de diferencias nulas validado |
| Corrección de Holm-Bonferroni monótona | `SUBSANADO` | `adj_p` escalonado con preservación de orden |
| Cochran's Q binario ($df=2$) | `SUBSANADO` | Sub-diccionario `cochran_q_consensus` |
| McNemar exacto con corrección | `SUBSANADO` | `post_hoc_mcnemar_holm` |
| Formateo de valores $p$ (nunca '0.000') | `SUBSANADO` | `format_p_value` |

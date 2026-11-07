# VALIDACIÓN FORMAL DE PRUEBAS NO PARAMÉTRICAS: FRIEDMAN, WILCOXON Y COCHRAN Q

**Proyecto:** NetDiagBench-L7  
**Fase:** Validación Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `VERIFICADO Y CONGELADO`

---

## 1. Justificación del Enfoque No Paramétrico

La evaluación comparativa de modelos de lenguaje en tareas de diagnóstico de fallas L7 en redes TCP/IP presenta particularidades métricas que invalidan los supuestos clásicos de normalidad (ANOVA):
1. **Asimetría y Discreción:** Las variables de acierto diagnóstico son proporciones discretas $\{0, 1/3, 2/3, 1\}$ derivadas de las 3 semillas agregadas por escenario.
2. **Distribución No Gaussiana de Latencias y Rúbricas:** Presencia de asimetría positiva en tiempos de inferencia y concentración en los extremos en rúbricas explicativas.
3. **Diseño de Medidas Repetidas en Bloques:** Cada escenario es evaluado por todos los modelos de la terna bajo las mismas condiciones (observaciones pareadas en bloques completos aleatorizados).

Por tanto, conforme a las directrices de Demšar (2006) para la comparación de clasificadores sobre múltiples conjuntos de datos, se adopta la **Prueba de Friedman** como contraste omnibus global y las **Pruebas de Wilcoxon con Signos** con ajuste de **Holm-Bonferroni** para el análisis post-hoc por pares, complementadas con **Cochran's Q** y **McNemar exacto** para variables dicotómicas de consenso.

---

## 2. Supuesto de Simetría de Wilcoxon y Justificación Metodológica

### 2.1 El Supuesto Matemático
La prueba de rangos con signo de Wilcoxon (Wilcoxon Signed-Rank Test) contrasta la hipótesis nula de que la distribución de las diferencias pareadas $D_s = M_{s, m_1} - M_{s, m_2}$ ($s = 1, \dots, 18$) tiene mediana cero ($H_0: \tilde{\theta} = 0$).

Para que el estadístico $W$ sea una prueba válida sobre la **mediana** de las diferencias (y no únicamente sobre la pseudomediana o estimador de ubicación de Hodges-Lehmann), la prueba asume formalmente que:
$$\text{La distribución de las diferencias } D_s \text{ es continua y simétrica alrededor de su mediana } \tilde{\theta}.$$

### 2.2 Evaluación del Supuesto en NetDiagBench-L7
1. **Métricas Continuas (Latencia y Velocidad tok/s):** Las diferencias de latencia entre pares de modelos tienden a exhibir simetría aproximada en torno a la diferencia central, satisfaciendo razonablemente el supuesto.
2. **Métricas de Acierto Diagnóstico (Proporciones Discretas):** Al tomar valores en $\{0, \pm 1/3, \pm 2/3, \pm 1\}$, la distribución de diferencias puede violar el supuesto de simetría si un modelo domina asimétricamente a otro (por ejemplo, muchas diferencias positivas de $+1/3$ frente a pocas o ninguna negativa).
3. **Alternativa y Complemento Metodológico:**
   - Cuando se viola el supuesto de simetría en diferencias discretas, la prueba de Wilcoxon evalúa formalmente la **pseudomediana de Hodges-Lehmann** ($\text{median}\{(D_i + D_j)/2\}$).
   - Para resolver esta limitación de manera distributivamente libre y sin supuestos de simetría, NetDiagBench-L7 implementa complementariamente la **Prueba de Cochran's Q** para el consenso binario global ($df = 2$) y las **Pruebas Post-Hoc de McNemar con Prueba Binomial Exacta** bidireccional (`binomtest`), las cuales son formalmente inmunes a la asimetría de diferencias continuas.

---

## 3. Prueba Global de Friedman ($df = 2$)

### 3.1 Estructura de la Matriz de Bloques
La prueba se aplica sobre la matriz $\mathbf{M} \in \mathbb{R}^{18 \times 3}$:
- **Filas (Bloques):** 18 escenarios de red L7 ($N = 18$).
- **Columnas (Tratamientos):** 3 modelos de la terna oficial ($k = 3$: GLM-4-9B-Chat, Qwen3-8B, Phi-4-mini-instruct).
- **Entrada $M_{s, m}$:** Rendimiento promedio del modelo $m$ en el escenario $s$ a través de las 3 semillas autorizadas `[42, 1337, 2026]`:
  $$M_{s, m} = \frac{1}{3} \sum_{i=1}^3 Y_{s, m, \text{seed}_i}$$

### 3.2 Estadístico de Prueba y Grados de Libertad
Los puntajes se ordenan en rangos por fila $r_{s, m} \in [1, 3]$ (empleando rangos medios en caso de empates). El estadístico de Friedman es:
$$\chi_F^2 = \frac{12 N}{k (k + 1)} \left[ \sum_{m=1}^k \bar{R}_m^2 - \frac{k (k + 1)^2}{4} \right]$$
donde $\bar{R}_m = \frac{1}{N} \sum_{s=1}^N r_{s, m}$.

Bajo $H_0$ (igualdad distributiva de los tres modelos):
$$\chi_F^2 \sim \chi^2(df = k - 1 = 2)$$

- **Grados de Libertad:** $df = 2$ inmutable.
- **Detección de Varianza Nula:** Si todos los modelos obtienen puntuaciones idénticas en todos los 18 escenarios, $\chi_F^2 = 0.0$, el contraste es indeterminado y se reporta `p = NA` con su causa registrada.

---

## 4. Pruebas Post-Hoc Pareadas de Wilcoxon y Corrección de Holm-Bonferroni

### 4.1 Familia Completa de Comparaciones ($m = 3$)
La familia de comparaciones pareadas consta estrictamente de $m_{\text{comp}} = \binom{3}{2} = 3$ contrastes:
1. `GLM-4-9B-Chat` vs. `Qwen3-8B`
2. `GLM-4-9B-Chat` vs. `Phi-4-mini-instruct`
3. `Qwen3-8B` vs. `Phi-4-mini-instruct`

### 4.2 Reglas Obligatorias de Holm-Bonferroni
Para controlar la tasa de error por familia (FWER $\le 0.05$):
1. **Conservación de la Familia Completa:** El ajuste step-down utiliza el tamaño de familia $m = 3$. Si una o dos comparaciones resultan indeterminadas (por ejemplo, diferencias nulas en todos los bloques), **el número de comparaciones de la familia NO se reduce a $n_{\text{valid}}$**. El multiplicador inicial para el p-value menor continúa siendo $m - 0 = 3$.
2. **Preservación de `p = NA`:** Las comparaciones indeterminadas conservan formalmente su valor `p_value_adjusted = None` y formateo `"p = NA"`, sin distorsionar el cálculo de las comparaciones computables.
3. **Procedimiento de Ajuste Monótono:**
   - Se ordenan los valores $p$ válidos: $p_{(1)} \le \dots \le p_{(n_{\text{valid}})}$.
   - Multiplicador en cada paso $k$: $\text{mult}_k = m_{\text{comp}} - k = 3 - k$ ($k = 0, 1, 2$).
   - Valor ajustado: $p_{(k)}^{\text{adj}} = \min(1.0, \; \max(\text{running\_max}, \; p_{(k)} \cdot \text{mult}_k))$.
   - Monotonicidad garantizada: $p_{(1)}^{\text{adj}} \le p_{(2)}^{\text{adj}} \le p_{(3)}^{\text{adj}}$.

---

## 5. Prueba Complementaria de Cochran's Q y McNemar Exacto

### 5.1 Consenso Binario y Estadístico Q ($df = 2$)
Definiendo la variable de consenso por mayoría simple ($\ge 2/3$ semillas correctas):
$$B_{s, m} = \mathbb{I}(M_{s, m} \ge 0.66) \in \{0, 1\}$$

El estadístico de Cochran's Q para $k=3$ tratamientos y $N=18$ bloques es:
$$Q = \frac{(k - 1) \left[ k \sum_{j=1}^k T_j^2 - \left( \sum_{j=1}^k T_j \right)^2 \right]}{k \sum_{i=1}^N R_i - \sum_{i=1}^N R_i^2}$$
donde $T_j = \sum_{i=1}^N B_{i, j}$ y $R_i = \sum_{j=1}^k B_{i, j}$.
Bajo $H_0$, $Q \sim \chi^2(df = 2)$. Si el denominador es cero (todos los modelos concuerdan en todos los escenarios), se reporta $Q = \text{None}$, $p = \text{NA}$.

### 5.2 Contraste Post-Hoc de McNemar Exacto
Para pares de modelos con frecuencias discordantes $b$ y $c$:
$$\text{Valor } p = \text{stats.binomtest}(\min(b, c), \; n = b + c, \; p = 0.5, \; \text{alternative="two-sided"}).\text{pvalue}$$
Si $b + c = 0$, se registra causa de indeterminación y $p = \text{NA}$. El ajuste de Holm-Bonferroni opera análogamente sobre la familia de $m = 3$ comparaciones.

---

## 6. Matriz de Conformidad y Estado de Requisitos

| Criterio Metodológico | Clasificación | Verificación Empírica |
|---|:---:|---|
| Supuesto de simetría de Wilcoxon documentado | `VERIFICADO` | Documentado en Sección 2; alternativa McNemar/Cochran implementada |
| Matriz de 18 bloques ($N=18$) | `VERIFICADO` | `compute_paired_friedman_and_wilcoxon` sobre 18 escenarios |
| Semillas autorizadas `[42, 1337, 2026]` | `VERIFICADO` | Semillas agregadas intra-escenario en `M_{s, m}` |
| Grados de libertad Friedman $df=2$ | `VERIFICADO` | `degrees_of_freedom: 2` explícito |
| Familia Holm-Bonferroni $m=3$ intacta | `VERIFICADO` | Multiplicador $3 - \text{rank}$; validado en `test_statistical_subsystem.py` |
| Preservación de `p = NA` en indeterminados | `VERIFICADO` | Indeterminados no colapsan a 1.000 ni reducen la familia |
| Cochran's Q binario ($df=2$) | `VERIFICADO` | Consenso $\ge 2/3$, chi-cuadrado con $df=2$ |
| McNemar binomial exacto post-hoc | `VERIFICADO` | `binomtest` bidireccional con ajuste Holm $m=3$ |

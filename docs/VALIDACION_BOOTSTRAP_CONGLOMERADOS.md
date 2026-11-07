# VALIDACIÓN FORMAL DE BOOTSTRAP POR CONGLOMERADOS ESTRATIFICADO

**Proyecto:** NetDiagBench-L7  
**Fase:** Validación Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Justificación del Bootstrap por Conglomerados (Cluster Bootstrap)

En el benchmarking de modelos de lenguaje sobre sistemas de telecomunicaciones, los datos exhiben una estructura jerárquica de dos niveles:
1. **Nivel 1 (Conglomerado / Cluster):** Escenario de red L7 ($N = 18$).
2. **Nivel 2 (Sub-unidad / Repetición):** Semilla estocástica ($n = 3$ repeticiones por escenario y modelo).

El muestreo simple de filas con reemplazo ($162$ filas) destruiría la correlación intra-escenario, violando el supuesto de independencia idéntica e inflando artificialmente la precisión estadística. Por tanto, el remuestreo debe realizarse a nivel de **conglomerado completo (Cluster Resampling)**:
- Cada vez que un escenario es seleccionado con reemplazo en una réplica bootstrap, **las 3 semillas correspondientes se incorporan de manera conjunta e íntegra**.

---

## 2. Estratificación Obligatoria: Emulado vs. Sintético

El diseño experimental de NetDiagBench-L7 integra dos entornos con diferente complejidad técnica y naturaleza operacional:
- **Estrato Emulado ($S_{\text{emu}}$, $N_{\text{emu}} = 3$):** Escenarios reales sobre Docker y Containerlab (`TLS-EXP-01`, `HTTP-502-01`, `DNS-SRV-01`).
- **Estrato Sintético ($S_{\text{syn}}$, $N_{\text{syn}} = 15$):** Escenarios de inyección controlada en laboratorio.

### 2.1 Algoritmo de Remuestreo Estratificado
Para garantizar que cada muestra bootstrap mantenga la representatividad estructural del experimento (proporción exacta $3:15$):

En cada réplica $b \in \{1, \dots, B\}$ ($B = 1000$):
1. Se extraen con reemplazo $3$ escenarios del conjunto $S_{\text{emu}}$.
2. Se extraen con reemplazo $15$ escenarios del conjunto $S_{\text{syn}}$.
3. Se unen los escenarios seleccionados para conformar la muestra bootstrap $\mathcal{S}^{(b)}$ de tamaño $18$.
4. **Propiedad Garantizada:** El 100% de las réplicas contiene exactamente 3 escenarios emulados y 15 sintéticos.

---

## 3. Remuestreo Pareado Simultáneo entre Modelos

Para posibilitar la estimación formal de las diferencias de rendimiento entre modelos ($\Delta$), el remuestreo de escenarios en la réplica $b$ es **idéntico para los tres modelos evaluados**:
$$\mathcal{S}_{\text{GLM}}^{(b)} = \mathcal{S}_{\text{Qwen}}^{(b)} = \mathcal{S}_{\text{Phi}}^{(b)} = \mathcal{S}^{(b)}$$

Esto permite calcular, para cada réplica $b$, la diferencia empírica pareada:
- $\Delta \text{Acc}_{(m_1 - m_2)}^{(b)} = \text{Acc}_{m_1}^{(b)} - \text{Acc}_{m_2}^{(b)}$
- $\Delta \text{F1}_{(m_1 - m_2)}^{(b)} = \text{F1}_{m_1}^{(b)} - \text{F1}_{m_2}^{(b)}$
- $\Delta \text{Speed}_{(m_1 - m_2)}^{(b)} = \text{Speed}_{m_1}^{(b)} - \text{Speed}_{m_2}^{(b)}$

A partir de estas distribuciones empíricas de diferencias ($B=1000$), se obtienen los intervalos de confianza pareados al 95%:
$$\text{IC}_{95\%}(\Delta) = \left[ q_{0.025}(\Delta^{(b)}), \; q_{0.975}(\Delta^{(b)}) \right]$$

---

## 4. Método de Estimación de Intervalos y Rechazo de "BCa"

### 4.1 Método Implementado: Percentil Empírico
Los intervalos de confianza al 95% se obtienen mediante los percentiles empíricos de la distribución bootstrap:
- Límite inferior: Percentil 2.5% ($q_{0.025}$)
- Límite superior: Percentil 97.5% ($q_{0.975}$)

### 4.2 Rechazo y Prohibición de la Etiqueta "BCa"
En auditorías metodológicas rigurosas, etiquetar intervalos como "BCa" (Bias-Corrected and Accelerated) sin estimar explícitamente:
1. El parámetro de sesgo $z_0 = \Phi^{-1}\left( \frac{1}{B} \sum \mathbb{I}(\hat{\theta}^* < \hat{\theta}) \right)$
2. El parámetro de aceleración $a$ derivado de las influencias de jackknife o momentos de tercer orden:
   $$a = \frac{\sum_{i=1}^N ( \bar{\theta}_{(\cdot)} - \hat{\theta}_{(i)} )^3}{6 \left[ \sum_{i=1}^N ( \bar{\theta}_{(\cdot)} - \hat{\theta}_{(i)} )^2 \right]^{3/2}}$$

constituye una tergiversación metodológica.

**Disposición Normativa en NetDiagBench-L7:**
- El método se denomina y documenta formal y exclusivamente como:  
  **`cluster_bootstrap_percentile`** (o `cluster_bootstrap_percentile_stratified`).
- Queda expresamente prohibido referirse a estos intervalos como "BCa" en los reportes, código y anexos.

---

## 5. Delimitación Epistemológica: IC vs. Pruebas de Hipótesis

Un error frecuente en benchmarking es confundir la estimación de intervalos de confianza vía bootstrap con pruebas de significancia estadística o cálculo de valores $p$.

En NetDiagBench-L7 rige la siguiente delimitación formal:
1. **Bootstrap por Conglomerados:** Cuantifica la **incertidumbre muestral**, el error estándar y el rango de variación plausible ($\text{IC}_{95\%}$) de las métricas descriptivas y de las diferencias de rendimiento.
2. **Pruebas No Paramétricas Formales (Friedman, Wilcoxon, Cochran Q, McNemar):** Contrastan hipótesis nulas ($H_0$) y generan los **valores $p$ formales** con corrección de comparaciones múltiples.
3. **El Bootstrap NO emite valores $p$** en el sistema.

---

## 6. Parámetros Operacionales Verificados en Código

```json
{
  "method": "cluster_bootstrap_percentile",
  "stratification": "emulated_vs_synthetic",
  "cluster_unit": "scenario_id",
  "n_clusters": 18,
  "n_strata_emulated": 3,
  "n_strata_synthetic": 15,
  "n_bootstrap": 1000,
  "confidence_level": 0.95,
  "seed": 42
}
```

---

## 7. Matriz de Conformidad y Estado de Auditoría

| Criterio Metodológico | Estado | Evidencia |
|---|---|---|
| Conglomerado = Escenario (18 unidades) | `SUBSANADO` | `compute_model_bootstrap_ci95` |
| Preservación de 3 semillas conjuntas | `SUBSANADO` | Extracción de todas las filas del escenario por réplica |
| Estratificación 3 emulados : 15 sintéticos | `SUBSANADO` | Sub-remuestreo independiente por estrato |
| Remuestreo pareado simultáneo entre modelos | `SUBSANADO` | `available_pairs` evaluados en la misma réplica $\mathcal{S}^{(b)}$ |
| Cálculo de $\text{IC}_{95\%}$ para $\Delta \text{Acc}$, $\Delta \text{F1}$, $\Delta \text{Speed}$ | `SUBSANADO` | `pairwise_differences` en diccionario de salida |
| 1000 réplicas con semilla reproducible (42) | `SUBSANADO` | `n_bootstrap=1000`, `rng = np.random.default_rng(42)` |
| Eliminación de terminología espuria "BCa" | `SUBSANADO` | Etiquetado como `cluster_bootstrap_percentile` |
| Separación estricta entre IC y valores $p$ | `SUBSANADO` | No se generan p-valores en bootstrap |

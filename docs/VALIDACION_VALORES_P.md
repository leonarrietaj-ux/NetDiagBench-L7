# VALIDACIÓN METODOLÓGICA DE VALORES P, HIGIENE DE REPORTE Y CONTROL DE FWER

**Proyecto:** NetDiagBench-L7  
**Fase:** Cierre Final de Auditoría Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Trazabilidad y Origen de los Valores P

En benchmarking de inteligencia artificial, la presentación de valores $p$ frecuentemente sufre de dos anomalías metodológicas:
1. Fabricar pseudo-valores $p$ a partir de remuestreos bootstrap empíricos.
2. Imprimir valores $p$ truncados a cero (`p = 0.000`) o convertir valores indeterminados en certezas estadísticas (`p = 1.000`).

**En NetDiagBench-L7 se establece la regla de trazabilidad estricta:**
Todo valor $p$ reportado en el sistema proviene directa y exclusivamente de un contraste de hipótesis implementado en una librería científica verificada (`scipy.stats`):

| Prueba Estadística | Función SciPy Utilizada | Hipótesis Nula Evaluada ($H_0$) | Variable Involucrada |
|---|---|---|---|
| **Friedman Omnibus** | `scipy.stats.friedmanchisquare` | Igualdad de distribución de rendimiento entre los 3 modelos | Exactitud promedio, Rúbrica, Velocidad, Latencia |
| **Wilcoxon Pareado** | `scipy.stats.wilcoxon(zero_method="pratt")` | Mediana de diferencias pareadas entre 2 modelos es cero | Diferencia por escenario ($N=18$) |
| **Cochran's Q** | `scipy.stats.chi2.sf(Q, df=2)` | Igualdad de proporciones de éxito de consenso entre los 3 modelos | Consenso binario ($\ge 2/3$ semillas correctas) |
| **McNemar Exacto** | `scipy.stats.binomtest(min(b, c), b+c, 0.5)` | Probabilidad de discordancia simétrica ($P(b) = P(c) = 0.5$) | Celdas discordantes entre 2 modelos |

---

## 2. Higiene de Reporte Formal (Norma APA 7 / IEEE) y Tratamiento de Indeterminación

La función `format_p_value` en `src/layer7_evaluator/statistical_analysis.py` implementa el estándar formal de reporte:

```python
def format_p_value(p: float | None) -> str:
    """
    Formatea valores p según norma formal APA / IEEE (nunca imprime '0.000').
    - Si p es None o NaN (prueba no calculable / indeterminada): retorna 'p = NA'.
    - Si p < 0.001: retorna 'p < 0.001'.
    - Si p >= 0.001: formatea con tres decimales (ej. 'p = 0.042', 'p = 1.000').
    """
    if p is None:
        return "p = NA"
    try:
        val = float(p)
        if math.isnan(val):
            return "p = NA"
        if val < 0.001:
            return "p < 0.001"
        return f"p = {val:.3f}"
    except (TypeError, ValueError):
        return "p = NA"
```

### 2.1 Reglas Metodológicas Estrictas
1. **Prohibición de `p = 0.000`:** Todo valor $p < 0.001$ se reporta como `p < 0.001`.
2. **Prohibición de enmascarar `None` o `NaN` como `p = 1.000`:** Si una prueba no puede calcularse por falta de varianza, división por cero o muestras no informativas, se reporta estrictamente como **`p = NA`**.
3. **Reserva Exclusiva de `p = 1.000`:** Se reporta `p = 1.000` **única y exclusivamente** cuando la prueba estadística haya producido ese valor como resultado numérico válido (por ejemplo, prueba binomial exacta de simetría con igual número de aciertos).
4. **Registro Explícito de la Causa de Indeterminación:** Cada contraste no calculable incluye un campo `indeterminacy_reason` que explica el origen matemático exacto.

---

## 3. Tratamiento de Casos sin Variabilidad

### 3.1 Varianza Nula en Prueba de Friedman
Cuando todos los modelos obtienen puntuaciones idénticas en todos los bloques (por ejemplo, exactitud 1.0 en todos los escenarios):
- La corrección por empates en el denominador del estadístico de Friedman se anula ($c = 0$), induciendo una división por cero ($\text{NaN}$).
- **Comportamiento en NetDiagBench-L7:** Se detecta la ausencia de variabilidad inter-tratamiento antes del cálculo. Se asigna `p_value = None`, `p_formatted = "p = NA"` y se registra:
  `"indeterminacy_reason": "Sin variabilidad entre modelos (puntajes idénticos en todos los bloques)"`.

### 3.2 Ausencia de Discordancia en Cochran's Q
En Cochran's Q, el denominador se define como:
$$\text{Den} = k \sum_{i=1}^N R_i - \sum_{i=1}^N R_i^2$$
Si en todos los escenarios o bien todos los modelos aciertan ($R_i = 3$) o bien todos fallan ($R_i = 0$), el denominador es exactamente cero ($3(3) - 3^2 = 0$).
- **Comportamiento en NetDiagBench-L7:** Se asigna `p_value = None`, `p_formatted = "p = NA"` y se registra:
  `"indeterminacy_reason": "Sin discordancia entre modelos en ningún bloque (denominador de Cochran Q es cero)"`.

### 3.3 Diferencias Nulas en Wilcoxon y McNemar
- **Wilcoxon:** Si todas las diferencias pareadas son cero ($d_i = 0 \; \forall i$), la suma de rangos con signo es nula. Se reporta `p = NA` con `indeterminacy_reason = "Todas las diferencias pareadas son cero (rendimiento idéntico en todos los bloques)"`.
- **McNemar:** Si $b + c = 0$ (cero casos discordantes entre dos modelos), la prueba binomial no posee ensayos informativos ($n=0$). Se reporta `p = NA` con `indeterminacy_reason = "Cero pares discordantes entre los dos modelos (concordancia idéntica en todos los escenarios)"`.

---

## 4. Control de Tasa de Error por Familia (FWER) con Holm-Bonferroni

Al realizar comparaciones post-hoc entre los tres modelos oficiales ($\binom{3}{2} = 3$ contrastes simultáneos), la corrección de Holm-Bonferroni se aplica **exclusivamente sobre los contrastes válidos (numéricos)**:
1. Se filtran los valores $p$ calculables ($p \neq \text{None}$).
2. Se ordenan ascendentemente: $p_{(1)} \le p_{(2)} \dots \le p_{(m_v)}$.
3. Se ajustan secuencialmente con multiplicador decreciente:
   $$p_{(i)}^{\text{adj}} = \min\left(1.0, \; \max_{j \le i} \left( (m_v - j + 1) \cdot p_{(j)} \right)\right)$$
4. Los contrastes indeterminados conservan `p_value_adjusted = None` y `p_formatted = "p = NA"`.

---

## 5. Matriz de Conformidad y Estado de Auditoría

| Criterio | Estado | Verificación |
|---|---|---|
| Valores $p$ derivados de pruebas formales | `SUBSANADO` | SciPy `friedmanchisquare`, `wilcoxon`, `binomtest`, `chi2.sf` |
| Prohibición de enmascarar `None`/`NaN` como `1.000` | `SUBSANADO` | Retorna `p = NA` verificado en pruebas unitarias |
| Registro de causa de indeterminación | `SUBSANADO` | Campo `indeterminacy_reason` en todos los contrastes |
| Conservación de `p = 1.000` solo para resultados válidos | `SUBSANADO` | `format_p_value(1.0) == "p = 1.000"` |
| Manejo de varianza nula en Friedman y Cochran Q | `SUBSANADO` | Verificado en `test_indeterminate_tests_produce_na_and_record_reason` |
| Formateo APA/IEEE `p < 0.001` (nunca `0.000`) | `SUBSANADO` | `format_p_value(0.000001) == "p < 0.001"` |

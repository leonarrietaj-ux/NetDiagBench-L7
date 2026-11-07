# VALIDACIÓN METODOLÓGICA DE VALORES P, HIGIENE DE REPORTE Y CONTROL DE FWER

**Proyecto:** NetDiagBench-L7  
**Fase:** Validación Estadística Pre-Parte 3/4  
**Rama:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Estado General:** `SUBSANADO`

---

## 1. Trazabilidad y Origen de los Valores P

En benchmarking de inteligencia artificial, la presentación de valores $p$ frecuentemente sufre de dos anomalías metodológicas:
1. Fabricar pseudo-valores $p$ a partir de remuestreos bootstrap empíricos (por ejemplo, contando cuántas veces $\Delta < 0$).
2. Imprimir valores $p$ truncados a cero (`p = 0.000`), violando las normas de publicación científica.

**En NetDiagBench-L7 se establece la regla de trazabilidad estricta:**
Todo valor $p$ reportado en el sistema proviene directa y exclusivamente de un contraste de hipótesis paramétrico o no paramétrico implementado en una librería científica verificada (`scipy.stats`):

| Prueba Estadística | Función SciPy Utilizada | Hipótesis Nula Evaluada ($H_0$) | Variable Involucrada |
|---|---|---|---|
| **Friedman Omnibus** | `scipy.stats.friedmanchisquare` | Igualdad de distribución de rendimiento entre los 3 modelos | Exactitud promedio, Rúbrica, Velocidad, Latencia |
| **Wilcoxon Pareado** | `scipy.stats.wilcoxon(zero_method="pratt")` | Mediana de diferencias pareadas entre 2 modelos es cero | Diferencia por escenario ($N=18$) |
| **Cochran's Q** | `scipy.stats.chi2.sf(Q, df=2)` | Igualdad de proporciones de éxito de consenso entre los 3 modelos | Consenso binario ($\ge 2/3$ semillas correctas) |
| **McNemar Exacto** | `scipy.stats.binomtest(min(b, c), b+c, 0.5)` | Probabilidad de discordancia simétrica ($P(b) = P(c) = 0.5$) | Celdas discordantes entre 2 modelos |

---

## 2. Higiene de Reporte Formal (Norma APA 7 / IEEE)

La función `format_p_value` en `src/layer7_evaluator/statistical_analysis.py` implementa el estándar formal de reporte:

```python
def format_p_value(p: float) -> str:
    """Formatea valores p según norma formal APA / IEEE (nunca imprime '0.000')."""
    if p is None or math.isnan(p):
        return "p = 1.000"
    if p < 0.001:
        return "p < 0.001"
    return f"p = {p:.3f}"
```

### 2.1 Justificación Científica
Un valor $p$ representa una probabilidad condicional bajo la hipótesis nula:
$$p = P(T \ge t_{\text{obs}} \mid H_0)$$
En modelos continuos o muestras finitas, $p$ es asintóticamente estrictamente positivo ($p > 0$). Reportar `p = 0.000` es matemáticamente incorrecto, sugiere certeza absoluta imposible y denota truncamiento numérico inadecuado. La notación canónica `p < 0.001` preserva la precisión del límite analítico.

---

## 3. Control de Tasa de Error por Familia (FWER) con Holm-Bonferroni

Al realizar comparaciones post-hoc entre los tres modelos oficiales ($\binom{3}{2} = 3$ contrastes simultáneos), la probabilidad de cometer al menos un error Tipo I (falso positivo) sin corrección se eleva a:
$$\alpha_{\text{global}} = 1 - (1 - 0.05)^3 \approx 14.26\%$$

### 3.1 Procedimiento Escalonado de Holm
Para controlar la FWER al nivel nominal $\alpha = 0.05$ manteniendo mayor potencia que la corrección clásica de Bonferroni:
1. Se calculan los 3 valores $p$ brutos: $p_1, p_2, p_3$.
2. Se ordenan ascendentemente: $p_{(1)} \le p_{(2)} \le p_{(3)}$.
3. Se comparan con los umbrales ajustados:
   - Para el menor: $\alpha_1 = \frac{0.05}{3} \approx 0.0167$. Si $p_{(1)} \le \alpha_1$, se rechaza $H_{0,(1)}$ y se continúa.
   - Para el intermedio: $\alpha_2 = \frac{0.05}{2} = 0.0250$. Si $p_{(2)} \le \alpha_2$, se rechaza $H_{0,(2)}$ y se continúa.
   - Para el mayor: $\alpha_3 = \frac{0.05}{1} = 0.0500$. Si $p_{(3)} \le \alpha_3$, se rechaza $H_{0,(3)}$.
4. En el reporte, los valores $p$ ajustados se calculan como:
   $$p_{(i)}^{\text{adj}} = \min\left(1.0, \; \max_{j \le i} \left( (m - j + 1) \cdot p_{(j)} \right)\right)$$
   garantizando la monotonicidad estricta $p_{(1)}^{\text{adj}} \le p_{(2)}^{\text{adj}} \le p_{(3)}^{\text{adj}}$.

---

## 4. Distinción entre Significancia Estadística y Relevancia Práctica

En el marco metodológico de NetDiagBench-L7, la significancia estadística ($p < 0.05$) es condición necesaria pero **no suficiente** para declarar superioridad técnica de un modelo.

El sistema reporta explícitamente y de forma diferenciada:
1. **Evidencia de No Azar (Inferencia):** Valor $p$ ajustado mediante Wilcoxon o McNemar.
2. **Magnitud del Efecto y Relevancia Operativa:**
   - Diferencia media absoluta ($\Delta \text{Acc}$, $\Delta \text{F1}$, $\Delta \text{Speed}$).
   - Intervalo de confianza al 95% para la diferencia ($\text{IC}_{95\%}(\Delta)$).
   - Puntaje compuesto multidimensional $40/20/20/20$ ($S = 0.40 A + 0.20 R + 0.20 V + 0.20 M$).
   - Umbral de elegibilidad técnica: $\text{Accuracy} \ge 0.70$.

Un modelo con una diferencia estadísticamente detectable pero con un $\Delta \text{Acc} < 0.02$ o que no supere el umbral del 70% queda calificado como inelegible, evitando conclusiones engañosas basadas exclusivamente en valores $p$.

---

## 5. Matriz de Conformidad y Estado de Auditoría

| Criterio | Estado | Verificación |
|---|---|---|
| Valores $p$ derivados de pruebas formales | `SUBSANADO` | SciPy `friedmanchisquare`, `wilcoxon`, `binomtest`, `chi2.sf` |
| Erradicación de pseudo-valores $p$ en bootstrap | `SUBSANADO` | El bootstrap produce únicamente intervalos de confianza |
| Prohibición estricta de `p = 0.000` | `SUBSANADO` | `format_p_value` probado en `test_format_p_value_hygiene` |
| Formateo APA/IEEE `p < 0.001` | `SUBSANADO` | Verificado para todo $p < 0.001$ |
| Corrección monótona de Holm-Bonferroni | `SUBSANADO` | Verificado en `TestFriedmanAndWilcoxon` |
| Separación entre significancia y tamaño del efecto | `SUBSANADO` | $\Delta$ e $\text{IC}_{95\%}$ reportados junto a $p$ |

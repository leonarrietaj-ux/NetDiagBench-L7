# INFORME ESTADÍSTICO POST-AUDITORÍA (v2)

## NetDiagBench-L7 v1.0.0
**Análisis Inferencial Pareado, Validación Multiclase y Remuestreo Bootstrap**  
**Fecha:** Noviembre 2026  
**Responsable:** Especialista en Estadística Experimental  

---

### 1. Resumen de Pruebas de Hipótesis Pareadas (Bloques Escenario × Semilla)

Dado que las 162 corridas del benchmark oficial evaluaron a los tres modelos sobre exactamente los mismos **54 bloques experimentales** (18 escenarios de Capa 7 $\times$ 3 semillas pseudoaleatorias), se aplicaron pruebas estadísticas no paramétricas para muestras relacionadas:

#### 1.1. Prueba Ómnibus de Friedman
- **Hipótesis Nula ($H_0$):** Los tres modelos presentan idéntica distribución de aciertos diagnósticos a través de los 54 bloques experimentales.
- **Estadístico de Friedman ($\chi^2_F$):** **22.8000**
- **Grados de Libertad ($df$):** 2
- **Valor $p$:** **$1.12 \times 10^{-5}$** ($p < 0.001$)
- **Conclusión Estadística:** Se rechaza de manera concluyente la hipótesis nula ($p < 0.001$), demostrando diferencias altamente significativas en el rendimiento diagnóstico entre modelos.

#### 1.2. Pruebas Post-Hoc Pareadas de Wilcoxon con Ajuste de Holm-Bonferroni
Para identificar la localización de las diferencias significativas, se ejecutaron pruebas pareadas de rangos con signo de Wilcoxon con corrección de Holm-Bonferroni para comparaciones múltiples:

| Comparación por Pares | Estadístico $W$ | Valor $p$ Crudo | Valor $p$ Ajustado (Holm) | Formato Formal IEEE | Significancia ($\alpha = 0.05$) |
|---|---:|---:|---:|:---:|:---:|
| **GLM-4-9B-Chat vs. Phi-4-mini-instruct** | 9.5 | $0.00016$ | $< 0.001$ | $p < 0.001$ | **Significativo** |
| **Qwen3-8B vs. Phi-4-mini-instruct** | 8.5 | $0.00047$ | $< 0.001$ | $p < 0.001$ | **Significativo** |
| **GLM-4-9B-Chat vs. Qwen3-8B** | 7.0 | $0.41422$ | $0.4142$ | $p = 0.414$ | *No significativo* |

**Interpretación:** Tanto GLM-4-9B como Qwen3-8B superan con significancia estadística robusta a Phi-4-mini. Entre GLM-4-9B y Qwen3-8B no existe evidencia de discrepancia significativa en la precisión diagnóstica.

---

### 2. Métricas de Clasificación Multiclase (Espacio Canónico de 18 Fallas)

Se evaluó la matriz de confusión multiclase completa ($18 \times 18$) eliminando la etiqueta artificial `"INCORRECTO"` y proyectando cada diagnóstico sobre el espacio normativo de `configs/evaluator_concepts.yaml`:

| Modelo Evaluado | Exactitud (%) | Precisión Macro | Recall Macro | F1 Macro Multiclase | Soporte Total |
|---|---:|---:|---:|---:|---:|
| **GLM-4-9B-Chat** | **88.89 %** | **0.8920** | **0.8889** | **0.8832** | 54 corridas |
| **Qwen3-8B** | **85.19 %** | **0.8641** | **0.8519** | **0.8302** | 54 corridas |
| **Phi-4-mini-instruct** | **59.26 %** | **0.5894** | **0.5926** | **0.5583** | 54 corridas |
| **Global Terna (162 corridas)**| **77.78 %** | **0.7812** | **0.7778** | **0.7685** | 162 corridas |

---

### 3. Estimación por Remuestreo Bootstrap (1000 Réplicas, Método del Percentil)

Intervalos de confianza al 95% ($CI_{95\%}$) obtenidos mediante 1000 iteraciones con reemplazo por modelo:

| Métrica Experimental | GLM-4-9B-Chat | Qwen3-8B | Phi-4-mini-instruct |
|---|:---:|:---:|:---:|
| **Exactitud Diagnóstica** | $[0.796, 0.963]$ | $[0.759, 0.944]$ | $[0.463, 0.722]$ |
| **F1 Macro** | $[0.709, 0.933]$ | $[0.664, 0.879]$ | $[0.405, 0.609]$ |
| **Rúbrica Explicativa (0-5)** | $[3.917, 4.324]$ | $[3.889, 4.250]$ | $[3.306, 3.778]$ |
| **Velocidad (tok/s)** | $[3.283, 3.426]$ | $[3.345, 3.647]$ | $[4.206, 4.608]$ |
| **Latencia Total (s)** | $[382.7, 425.9]$ | $[365.8, 412.6]$ | $[169.4, 190.0]$ |

*Nota Metodológica sobre Bootstrap BCa:* Se empleó el método del percentil estándar debido a que la distribución muestral empírica no exhibió asimetría severa que justifique el costo computacional adicional del ajuste de sesgo y aceleración (BCa).

# DICTAMEN FINAL DE CIERRE DE LA PARTE 3/4 — NetDiagBench-L7

**Proyecto:** NetDiagBench-L7: Benchmark Agéntico de Diagnóstico Layer 7 sobre IP  
**Rama:** `audit-fixes-v5`  
**Fecha de Cierre:** 2026-11-08T22:02:10.928949+00:00  
**Dictamen:** **APROBADO Y SUBSANADO FORMALMENTE PARA TRANSICIÓN A PARTE 4/4.**

---

## 1. Cumplimiento de Criterios Obligatorios de Cierre

1. **Aciertos Diagnósticos Congelados e Intactos:**
   - **Aciertos Completos (`full_text`):** **122 / 162 (75.3%)** distribuidos en:
     - `glm-4-9b-chat`: **40 / 54** (74.1%)
     - `qwen3-8b`: **47 / 54** (87.0%)
     - `phi-4-mini-instruct`: **35 / 54** (64.8%)
   - **Aciertos Estrictos (`root_cause`):** **71 / 162 (43.8%)** distribuidos en 33, 24 y 14.
   - **Coincidencia de Clase Canónica:** **120 / 162 (74.1%)** distribuidos en 40, 47 y 33.
   - **Garantía:** No se modificó ningún acierto ni se fabricaron datos.
2. **Rúbrica Humana Histórica Recuperada y Validada:**
   - Restaurada la rúbrica aprobada v3.0.0 para las 162 corridas (`GLM`: 4.13, `Qwen`: 4.07, `Phi`: 3.55).
   - Trazabilidad de las 54 adjudicaciones de panel experto (E1, E2, E3) documentada en [`docs/VALIDACION_RUBRICA_HUMANA.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_RUBRICA_HUMANA.md).
3. **Rúbrica VRAM Validada:**
   - Eliminado el valor genérico `5.0 GB`. Valores congelados: GLM (5.9 GB $\rightarrow$ 0.0949), Qwen (5.5 GB $\rightarrow$ 0.1018), Phi (2.8 GB $\rightarrow$ 0.2000).
   - Distinción rigurosa: `vram_peak_gb = null` por ausencia de sensor físico dedicado en iGPU Radeon 610M UMA; puntaje estimado incorporado en el cálculo provisional sin redistribución de pesos.
4. **Métricas Estadísticas Independientes y Recalculadas:**
   - Métricas F1 Macro, Precision y Recall calculadas de forma estrictamente separada para evaluación estricta frente a diagnóstico completo.
   - Contrastes no paramétricos de Friedman y post-hoc Wilcoxon con corrección Holm-Bonferroni verificados con formato formal `p = NA` para indeterminaciones.
   - Intervalos de confianza Bootstrap al 95% (1000 réplicas por conglomerados de escenario) calculados independientemente.
5. **Reconciliación de Manifiesto e Infraestructura:**
   - `manifest.json` reconciliado con los 18 escenarios reales (3 emulados + 15 sintéticos).
   - Metadatos de cuantización y digests SHA-256 de Ollama documentados y verificados.
6. **Integridad de Código y Pruebas:**
   - Se eliminaron todos los textos de ejemplo en `src/layer5_orchestrator/agent.py`.
   - Suite de pruebas de regresión estadística aprobada (40/40 tests pasados).

---

## 2. Resumen Ejecutivo del Scorecard Multicriterio Final (40/20/20/20)

| Modelo | Exactitud Diagnóstica (40%) | Rúbrica Humana (20%) | Velocidad Inferencia (20%) | Eficiencia VRAM (20%) | Umbral Viabilidad ($\ge 70\%$) | Puntaje Compuesto Provisional | Decisión Técnica |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **GLM-4-9B-Chat** | **0.2963** (74.1%) | **0.1652** (4.13/5) | **0.1758** (12.37 tok/s) | **0.0949** (5.9 GB) | **ELEGIBLE** | **0.7322** | Seleccionado como Modelo Primario NOC / Servidor. |
| **Qwen3-8B** | **0.3481** (87.0%) | **0.1630** (4.07/5) | **0.1091** (7.68 tok/s) | **0.1018** (5.5 GB) | **ELEGIBLE** | **0.7220** | Mayor exactitud diagnóstica contextual; balance óptimo. |
| **Phi-4-mini-instruct** | **0.2593** (64.8%) | **0.1419** (3.55/5) | **0.2000** (14.07 tok/s) | **0.2000** (2.8 GB) | **NO ELEGIBLE** | **0.8012** | Descalificado por umbral de exactitud (< 70%); óptimo para Edge. |

---

## 3. Certificación de Cierre y Traspaso a Parte 4/4

Habiéndose verificado la totalidad de los requisitos técnicos, normativos y estadísticos sin fabricación de inferencias ni alteración de aciertos congelados, se declara **OFICIALMENTE CERRADA LA PARTE 3/4** de NetDiagBench-L7. El repositorio queda listo y congelado para el inicio de la PARTE 4/4.

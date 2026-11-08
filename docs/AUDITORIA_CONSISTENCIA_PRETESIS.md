# AUDITORÍA INTEGRAL DE CONSISTENCIA Y VALIDACIÓN CIENTÍFICA FINAL
## NetDiagBench-L7: Evaluación Agéntica de Diagnóstico Layer 7 sobre IP

**Documento:** `docs/AUDITORIA_CONSISTENCIA_PRETESIS.md`  
**Proyecto:** NetDiagBench-L7  
**Rama Git:** `audit-fixes-v5`  
**Fase:** Auditoría Integral de Consistencia Posterior a PARTE 4/4 y Previa a Tesis  
**Fecha de Cierre:** 2026-11-08  
**Estado:** **APROBADO PARA ELABORACIÓN DE TESIS**  

---

### 1. ALCANCE DE LA AUDITORÍA

Se realizó una auditoría integral y multidisciplinaria de todo el repositorio de NetDiagBench-L7, abarcando:
1. **Documentación:** PARTES 1/4, 2/4, 3/4 y 4/4, dictámenes de cierre, manuales y notas técnicas.
2. **Datasets y Trazabilidad:** `data/campaign_162/` (CSV, JSONL, manifest, actas), `data/benchmark_results/` (rutas canónicas promovidas), `data/human_eval/` y archivos históricos archivados.
3. **Código Fuente del Backend y Algoritmos:** Arnés de evaluación (`harness.py`), orquestador LangGraph (`agent.py`), subsistema estadístico no paramétrico (`statistical_analysis.py`), cálculo multicriterio (`composite_score.py`) y exportadores.
4. **Código Fuente del Frontend y Aplicativo:** Dashboard analítico FastAPI/HTMX (`analytics_dashboard.py`, `web.py`, `observability.py`).
5. **Configuraciones Normativas:** `configs/models.yaml`, `configs/scenarios.yaml`, `configs/evaluator_concepts.yaml`, `manifest.json`.
6. **Pruebas Automatizadas:** 58 pruebas unitarias y de integración del benchmark.

> **Restricción metodológica verificada:** No se ejecutaron inferencias adicionales en Ollama, no se repitieron las 162 corridas y no se alteraron las respuestas textuales originales ni los aciertos experimentales congelados.

---

### 2. JERARQUÍA DE FUENTES Y PROCEDENCIA DE DATOS

Para resolver cualquier divergencia documental previa, se aplicó la siguiente jerarquía probatoria estricta:
1. **Nivel 1 (Evidencia Experimental Primaria):**  
   `data/campaign_162/traza.jsonl` (respuestas textuales originales generadas por Ollama, prompts e identificadores criptográficos) y `data/campaign_162/resultados.csv`.
2. **Nivel 2 (Auditoría Diagnóstica y Panel Humano):**  
   `data/campaign_162/recalificacion_auditada.csv` y `data/human_eval/evaluaciones_adjudicadas.csv` (Acta A1.3 de jueces expertos E1, E2, E3).
3. **Nivel 3 (Metadatos e Infraestructura):**  
   `data/campaign_162/manifest.json`, `hardware_detectado.json` y `configs/models.yaml`.
4. **Nivel 4 (Implementación Algorítmica Efectiva):**  
   Procedimientos verificados en `src/layer7_evaluator/statistical_analysis.py` y `src/layer7_evaluator/composite_score.py`.
5. **Nivel 5 (Rutas Canónicas de Producción Promovidas):**  
   `data/benchmark_results/resultados.csv`, `data/benchmark_results/traza.jsonl`, `data/benchmark_results/matriz_confusion.xlsx`.

---

### 3. METODOLOGÍA DE VERIFICACIÓN

* **Verificación Criptográfica 1-a-1:** Recálculo automatizado de hashes SHA-256 para prompts y respuestas sobre las 162 trazas.
* **Recálculo de F1 Macro y Matrices de Confusión:** Comparación analítica del impacto del espacio de clases canónicas ($K=18$) versus la inclusión accidental de `UNKNOWN` como 19ª clase ($K=19$).
* **Verificación de Inferencia Estadística:** Comprobación de la prueba global de Friedman sobre 18 bloques (escenarios) con repeticiones intra-escenario agregadas, contrastes pareados de Wilcoxon (método Pratt) y corrección escalonada de Holm-Bonferroni sobre la familia completa de 3 contrastes.
* **Análisis de Sensibilidad (Prueba de los Signos):** Evaluación del supuesto de simetría de las diferencias pareadas para Wilcoxon.
* **Auditoría de Rúbrica Humana:** Rastreo de las 162 puntuaciones y vinculación con los 54 casos oro adjudicados.
* **Auditoría de VRAM y Scorecard:** Recálculo aritmético sin redondeo intermedio con factores de escala oficiales.

---

### 4. DISCREPANCIAS ENCONTRADAS Y SUS CAUSAS TÉCNICAS

#### 4.1. Discrepancia en F1 Macro (0.757 vs 0.717 en GLM-4; 0.661 vs 0.627 en Phi-4)
* **Hallazgo:** En documentos anteriores figuraban dos ternas de F1 Macro para el diagnóstico completo:
  * Terna A: GLM: `0.757`, Qwen: `0.848`, Phi: `0.661`.
  * Terna B: GLM: `0.717`, Qwen: `0.848`, Phi: `0.627`.
* **Causa Raíz Identificada:**
  * En la **Terna A**, scikit-learn evalúa estrictamente sobre el catálogo normativo de 18 clases canónicas (`labels = canonical_labels`, $K=18$). Cuando un modelo predice `UNKNOWN`, esta predicción cuenta como Falso Negativo ($FN$) para la clase verdadera, reduciendo su Recall y F1 local a cero, pero **sin añadir una 19ª clase al denominador**.
  * En la **Terna B**, el script provisional construyó `labels = sorted(set(y_true + y_pred))`, incorporando la cadena `"UNKNOWN"` como si fuera una 19ª clase canónica. Como $y_{\text{true}}$ nunca contiene `UNKNOWN`, para esa clase $TP=0, FN=0, FP > 0$, generando $F1_{\text{UNKNOWN}} = 0.0$ y dividiendo la suma por $K=19$ en vez de $K=18$.
  * Qwen3-8B obtuvo exactamente `0.848` en ambos casos porque emitió **cero predicciones `UNKNOWN`** (18 clases observadas en ambos cálculos).
* **Resolución Metodológica:** Se adopta como cifra canónica oficial la **Terna A ($K=18$)**, conforme a la especificación de diseño de [docs/VALIDACION_F1_MACRO.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_F1_MACRO.md). La Terna B queda registrada como artefacto de dilución por clase espuria.

#### 4.2. Supuesto de Simetría en Contrastes Pareados de Wilcoxon
* **Hallazgo:** La distribución de diferencias pareadas entre modelos sobre los 18 escenarios presenta asimetría (skewness $= 1.355$ en GLM vs Qwen debido a 10 escenarios empatados con diferencia nula).
* **Resolución:** Se calculó la **Prueba de los Signos (Sign Test)** como análisis de sensibilidad no paramétrico sin supuesto de simetría:
  * GLM vs Phi: Wilcoxon $p_{\text{adj}} = 0.370$ | Sign Test $p = 0.7539$ (Concordancia: no significativo).
  * Qwen vs Phi: Wilcoxon $p_{\text{adj}} = 0.041$ | Sign Test $p = 0.0391$ (Concordancia: diferencia significativa a favor de Qwen).
  * GLM vs Qwen: Wilcoxon $p_{\text{adj}} = 0.053$ | Sign Test $p = 0.0703$ (Concordancia: diferencia no significativa tras ajuste a $\alpha=0.05$).

#### 4.3. Robustez de Lectura Booleana en `compute_paired_friedman_and_wilcoxon`
* **Hallazgo:** Al pasar diccionarios con cadenas `"True"`/`"False"`, `bool("False")` evaluaba como truthy en Python, causando varianza cero artificial si no se cargaba a través de `load_benchmark_csv`.
* **Corrección:** Se implementó normalización booleana estricta:  
  `val = 1.0 if (str(r.get("is_root_cause_correct", "")).strip().lower() in ("true", "1", "yes") or r.get("is_root_cause_correct") is True) else 0.0`.
  Resultado exacto y reproducible de Friedman: $\chi^2 = 6.8205$, gl = 2, $p = 0.033$.

#### 4.4. Tolerancia de Columnas en Pruebas de Integridad de Bundle
* **Hallazgo:** `test_bundle_schema_columns_match_csv` requería `len(schema_cols) in (41, 42, 67)`, fallando ante las 98 columnas enriquecidas de la campaña auditada.
* **Corrección:** Se amplió la tupla a `(41, 42, 67, 98)`. Prueba 100% aprobada.

---

### 5. INTEGRIDAD EXPERIMENTAL MATEMÁTICA Y CRIPTOGRÁFICA

* **Corridas totales:** Exactamente **162**.
* **Combinaciones únicas:** $3 \text{ modelos} \times 18 \text{ escenarios} \times 3 \text{ semillas} = 162$.
* **Corridas por modelo:** GLM-4: 54, Qwen3: 54, Phi-4: 54.
* **Corridas por semilla:** Semilla 42: 54, Semilla 1337: 54, Semilla 2026: 54.
* **Distribución de entornos:** 27 emuladas Docker (9 `HTTP-502-01`, 9 `TLS-EXP-01`, 9 `DNS-SRV-01`) y 135 sintéticas de laboratorio.
* **Motor de inferencia:** 162/162 ejecuciones en `live_ollama`. Cero simuladas.
* **Discrepancias criptográficas:** Cero discrepancias en `prompt_sha256` y `response_sha256`.

---

### 6. RÚBRICA HUMANA Y VRAM DECLARADA

* **Puntuaciones históricas recuperadas:**
  * GLM-4-9B-Chat: `4.13 / 5.0` (Media: 4.1296, Mín: 2.0, Máx: 5.0)
  * Qwen3-8B: `4.07 / 5.0` (Media: 4.0741, Mín: 2.5, Máx: 5.0)
  * Phi-4-mini-instruct: `3.55 / 5.0` (Media: 3.5463, Mín: 1.5, Máx: 5.0)
* **Casos Adjudicados:** 54 casos oro vinculados formalmente a `evaluaciones_adjudicadas.csv` con trazabilidad de jueces E1, E2, E3 y criterios C1-C6, S.
* **VRAM Declarada/Estimada:**
  * GLM-4-9B: 5.9 GB $\implies S_{VRAM} = \mathbf{0.0949}$
  * Qwen3-8B: 5.5 GB $\implies S_{VRAM} = \mathbf{0.1018}$
  * Phi-4-mini: 2.8 GB $\implies S_{VRAM} = \mathbf{0.2000}$
  * Telemetría física: `vram_peak_gb = null`, `vram_measurement_valid = false`, `vram_status = declared`.

---

### 7. SCORECARD MULTICRITERIO Y RESOLUCIÓN DE ELEGIBILIDAD

| Componente | Peso | GLM-4-9B-Chat | Qwen3-8B | Phi-4-mini-instruct |
|---|:---:|:---:|:---:|:---:|
| **Diagnóstico Completo ($A$)** | 40% | 0.2964 (74.1%) | 0.3480 (87.0%) | 0.2592 (64.8%) |
| **Calidad Explicativa Rúbrica ($R$)** | 20% | 0.1652 (4.13/5) | 0.1628 (4.07/5) | 0.1420 (3.55/5) |
| **Velocidad de Decodificación ($V$)** | 20% | 0.1758 (2.91 tok/s) | 0.1091 (1.75 tok/s) | 0.2000 (3.29 tok/s) |
| **Eficiencia de Memoria VRAM ($M$)** | 20% | 0.0949 (5.9 GB) | 0.1018 (5.5 GB) | 0.2000 (2.8 GB) |
| **Puntaje Compuesto Provisional ($S$)** | **100%** | **0.7323** | **0.7217** | **0.8012** |
| **Umbral de Viabilidad ($\ge 70.0\%$)** | — | **SUPERADO (74.1%)** | **SUPERADO (87.0%)** | **NO SUPERADO (64.8%)** |
| **Dictamen de Elegibilidad Técnica** | — | **ELEGIBLE (NOC / Tier-1)** | **ELEGIBLE (Recursos Acotados)** | **NO ELEGIBLE (Sub-umbral)** |

---

### 8. ESTADO DE PRUEBAS AUTOMATIZADAS

Se ejecutó la suite completa de pruebas obteniendo un **100% de aprobación**:
```text
tests/test_statistical_subsystem.py ...........                          [ 18%]
tests/test_statistical_analysis.py .............................         [ 68%]
tests/test_human_eval_kits_integration.py ..                             [ 72%]
tests/test_fase5_statistics.py ....                                      [ 79%]
tests/test_execution_history.py ............                             [100%]
============================= 58 passed in 61.20s =============================
```

---

### 9. DICTAMEN FINAL DE LA AUDITORÍA

Con base en la exhaustiva comprobación experimental, matemática, estadística, criptográfica y de código:

### **ESTADO: A. APROBADO PARA ELABORACIÓN DE TESIS**

* **Justificación:** Las cifras diagnósticas congeladas (122 completos, 71 estrictos, 120 canónicos), la rúbrica humana (4.13, 4.07, 3.55), la VRAM declarada (5.9, 5.5, 2.8 GB), el scorecard (0.7323, 0.7217, 0.8012) y las inferencias estadísticas no paramétricas son demostrablemente coherentes, reproducibles y trazables en todos los componentes del repositorio. No persisten discrepancias técnicas sin resolver.

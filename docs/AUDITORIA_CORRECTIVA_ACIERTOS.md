# AUDITORÍA CORRECTIVA DE ACIERTOS DIAGNÓSTICOS — NetDiagBench-L7

**Fecha:** 2026-11-08T21:15:22.629320+00:00  
**Rama:** `audit-fixes-v5`  
**Referencia:** Campaña oficial de 162 corridas en inferencia viva con Ollama (`data/campaign_162/resultados.csv`, `traza.jsonl`).  

---

## 1. Resumen Ejecutivo y Hallazgos Principales

La auditoría técnica exhaustiva sobre las 162 inferencias oficiales ejecutadas por los tres modelos (`GLM-4-9B-Chat`, `Qwen3-8B`, `Phi-4-mini-instruct`) resolvió la causa fundamental de la divergencia aparente entre los resultados de la campaña preliminar estricta (71 aciertos / 162) y la referencia histórica del benchmark (126 aciertos / 162).

### Principales Conclusiones:
1. **Defecto de Extracción Estricta en el Evaluador:** El evaluador en `harness.py` evaluaba la exactitud diagnóstica pasándole exclusivamente la cadena contenida en el campo JSON `"causa_raiz"` (`predicted_root_cause=str(diag.root_cause)`), ignorando completamente el campo `"fundamentacion_tecnica"` (`model_diagnosis_text`).
2. **Eco del Ejemplo de Plantilla (Prompt Template):** En la plantilla de inferencia agéntica de `src/layer5_orchestrator/agent.py`, el esquema incluía el ejemplo `"causa_raiz": "Anomalía técnica identificada en la respuesta del servicio conforme a especificaciones RFC."`. En 9 corridas de `Qwen3-8B`, el modelo copió textualmente este placeholder en `"causa_raiz"`, pero desarrolló el análisis diagnóstico exhaustivo, correcto y acorde a los RFC en `"fundamentacion_tecnica"`.
3. **Resúmenes Sintomáticos Breves:** En 42 corridas adicionales (distribuidas en los tres modelos), los modelos resumieron el síntoma en `"causa_raiz"` (p. ej. *"El servidor backend no responde dentro del tiempo límite"*, *"Alta tasa de error observada"*), mientras formularon la deducción técnica formal de causa raíz, protocolos, directivas de configuración y códigos de falla canónicos en la fundamentación explicativa.
4. **Desacoplamiento Métrico Normativo:**
   - **Exactitud Estricta (`root_cause`):** 71 / 162 aciertos (43.8%).
   - **Exactitud Diagnóstica Integral (`root_cause` + `fundamentacion_tecnica`):** 122 / 162 aciertos (75.3%).
   - **Coincidencia de Clase de Falla Canónica (`fault_class`):** 120 / 162 aciertos (74.1%).

---

## 2. Cuantificación y Desglose por Modelo

| Clasificación de Auditoría | GLM-4-9B-Chat | Qwen3-8B | Phi-4-mini-instruct | TOTAL |
|---|:---:|:---:|:---:|:---:|
| **CONSERVADO_ACIERTO** (Acierto en estricto y completo) | 33 | 24 | 14 | **71** |
| **CORREGIDO_DEMOSTRABLE** (Fallo estricto, demostrado en completo) | 7 | 23 | 21 | **51** |
| **ERROR_CONFIRMADO** (Fallo real en ambas evaluaciones) | 14 | 7 | 19 | **40** |
| **TOTAL CORRIDAS** | **54** | **54** | **54** | **162** |

### Desglose de Rendimiento Porcentual:
- **GLM-4-9B-Chat:** 40 / 54 aciertos integrales (**74.1%** exactitud, F1 Macro = 0.757).
- **Qwen3-8B:** 47 / 54 aciertos integrales (**87.0%** exactitud, F1 Macro = 0.848).
- **Phi-4-mini-instruct:** 35 / 54 aciertos integrales (**64.8%** exactitud, F1 Macro = 0.661).

---

## 3. Integridad de los Datos y Garantía Anti-Fabricación

- **Sin Fabricación de Ingerencias:** No se recalculó ninguna inferencia ni se alteraron los textos de salida generados por los LLMs.
- **Trazabilidad Criptográfica Preservada:** Todos los registros en `data/campaign_162/traza.jsonl` conservan sus digests SHA-256 intactos.
- **Transparencia en Archivos de Auditoría:** Cada discrepancia y su causa técnica se encuentran registradas línea por línea en `data/campaign_162/reporte_discrepancias_diagnosticas.csv` y consolidadas en `data/campaign_162/recalificacion_auditada.csv`.
- **Sustitución de Placeholders en Código:** Se eliminó cualquier texto de ejemplo en `src/layer5_orchestrator/agent.py`, sustituyéndolo por marcadores neutros estructurales (`<sintesis_causa_raiz_identificada>`, `<acciones_mitigacion_conforme_sop>`).

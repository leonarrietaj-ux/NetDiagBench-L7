# AUDITORÍA INTEGRAL DEL REPOSITORIO, APLICATIVO Y DEPURACIÓN CONTROLADA
## NetDiagBench-L7: Evaluación de Modelos de Lenguaje en Diagnóstico Layer 7 sobre IP

**Fecha:** 2026-11-08  
**Rama:** `audit-fixes-v5`  
**Fase:** PARTE 4/4 — Auditoría Integral, Sincronización y Depuración (Sección 14)  

---

### 1. Inventario General del Repositorio y Clasificación de Archivos

Se realizó un escaneo exhaustivo de los directorios del proyecto, categorizando cada componente conforme al criterio obligatorio:

| Categoría | Descripción y Criterio | Ejemplos Representativos | Acción / Tratamiento |
|---|---|---|---|
| **OFICIALES** | Conjuntos de datos, configuraciones y artefactos consolidados del benchmark. | `data/benchmark_results/resultados.csv`, `traza.jsonl`, `dataset_bundle.json`, `configs/models.yaml`, `configs/scenarios.yaml`, `manifest.json` | **Conservados y promovidos como fuente de verdad.** |
| **HISTÓRICOS** | Evidencias previas, datasets preliminares y registros de corridas que sustentan la trazabilidad científica. | `data/benchmark_results/resultados_auditados_v1.1.csv`, `data/benchmark_results/resultados_recalculados.csv`, `data/historical_runs_archive/archive_*`, `data/human_eval/evaluaciones_adjudicadas.csv` | **Preservados intactos en disco y archivo histórico.** |
| **ACTIVOS** | Código fuente del backend, frontend, orquestación, analizador estadístico, arnés y suite de pruebas. | `src/layer1_lab/`, `src/layer4_inference/`, `src/layer5_orchestrator/agent.py`, `src/layer6_interface/web.py`, `src/layer7_evaluator/composite_score.py`, `src/layer7_evaluator/statistical_analysis.py`, `tests/` | **Mantenidos en ejecución y sincronizados con métricas oficiales.** |
| **REGENERABLES** | Entregables derivados construidos determinísticamente a partir de `resultados.csv`. | `data/benchmark_results/benchmark_l7_consolidado.xlsx`, `informe_consolidado.html`, `resultados_resumen.md`, `analisis_correlacional.md`, `informe_modelos_seleccionados.json` | **Regenerados al 100% sobre los datos consolidados.** |
| **OBSOLETOS** | Informes preliminares desactualizados o duplicados superados por la versión final. | Versiones intermedias de propuestas de actualización académica superadas por los dictámenes finales. | **Revisados, etiquetados como históricos y sincronizados.** |
| **TEMPORALES** | Scripts o archivos generados durante inspecciones transitorias. | `scripts/targeted_profile_update.py`, `scripts/fix_load_benchmark_csv.py`, `scripts/patch_vram_none.py` | **Eliminados de forma segura tras cumplir su cometido.** |

---

### 2. Sincronización de las Cuatro Partes

* **PARTE 1/4 ([docs/INFORME_PARTE_1.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/INFORME_PARTE_1.md)):** Valida el arnés, los 18 escenarios, la orquestación LangGraph y la disponibilidad de Ollama con los 3 modelos. Se mantuvo como antecedente técnico formal.
* **PARTE 2/4 ([docs/INFORME_PARTE_2.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/INFORME_PARTE_2.md)):** Documenta la suite de observabilidad, las 46 pruebas automatizadas, el protocolo de promoción atómica y la integración de la rúbrica humana previa. Se mantuvo como referencia de ingeniería.
* **PARTE 3/4 ([docs/INFORME_PARTE_3.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/INFORME_PARTE_3.md) y [docs/DICTAMEN_FINAL_CIERRE_PARTE_3.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/DICTAMEN_FINAL_CIERRE_PARTE_3.md)):** Congela la ejecución de las 162 corridas experimentales en Ollama real, desglosa las tres métricas independientes y recupera la rúbrica humana histórica de 54 casos adjudicados.
* **PARTE 4/4 ([docs/INFORME_PARTE_4.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/INFORME_PARTE_4.md) y [docs/DICTAMEN_FINAL_NETDIAGBENCH_L7.md](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/DICTAMEN_FINAL_NETDIAGBENCH_L7.md)):** Culmina la promoción definitiva a las rutas canónicas del benchmark, actualiza los perfiles en el aplicativo y emite el dictamen de cierre.

---

### 3. Módulos del Aplicativo Modificados y Sincronizados

1. **`src/layer7_evaluator/composite_score.py`:**
   - Incorporación de `OFFICIAL_DECLARED_VRAM_GB` con valores exactos: GLM 5.9 GB, Qwen 5.5 GB, Phi 2.8 GB.
   - Eliminación del fallback genérico de `5.0 GB`.
   - Jerarquía de selección y cómputo de puntajes: GLM `0.0949`, Qwen `0.1018`, Phi `0.2000`.
   - Preservación de `vram_peak_gb = null` y `vram_measurement_valid = false`.
   - Filtrado previo obligatorio de exactitud diagnóstica ($\ge 70.0\%$) para elegibilidad.
2. **`src/layer7_evaluator/statistical_analysis.py`:**
   - Actualización de `MODEL_PROFILES` en el diccionario canónico de recomendaciones:
     - GLM-4-9B: 74.1% exactitud completa (40/54), 61.1% estricta (33/54), 4.13/5.0 rúbrica, 0.7323 score compuesto (**ELEGIBLE**).
     - Qwen3-8B: 87.0% exactitud completa (47/54), 44.4% estricta (24/54), 4.07/5.0 rúbrica, 0.7217 score compuesto (**ELEGIBLE**).
     - Phi-4-mini: 64.8% exactitud completa (35/54), 25.9% estricta (14/54), 3.55/5.0 rúbrica, 0.8012 score compuesto (**NO ELEGIBLE** por umbral).
   - Manejo seguro de `None` en `load_benchmark_csv`, `descriptive_stats` y `run_correlation_analysis` para compatibilidad con sensores ausentes de VRAM.
   - Formateo formal de valores $p$ según norma APA/IEEE (`p = NA` en contrastes indeterminados).
3. **`src/layer5_orchestrator/agent.py`:**
   - Reemplazo del placeholder genérico por sintaxis neutra estructurada (`<sintesis_causa_raiz_identificada>`, `<acciones_mitigacion_conforme_sop>`).

---

### 4. Interfaces y Vistas del Aplicativo Sincronizadas

* **Dashboard Analítico ([src/layer6_interface/analytics_dashboard.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/src/layer6_interface/analytics_dashboard.py) / `/analitica`):** Consume `/api/comparative-report` y `/api/correlation-analysis`, reflejando automáticamente la exactitud completa del 74.1%, 87.0% y 64.8% junto con el score compuesto oficial.
* **Vistas HTMX y Exportaciones Web ([src/layer6_interface/web.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/src/layer6_interface/web.py)):**
  - `/api/comparative-report`: Devuelve el resumen comparativo alineado con los 162 registros consolidados.
  - `/api/correlation-analysis`: Devuelve correlaciones y pruebas de significancia no paramétricas actualizadas.
  - `/api/export/excel`: Descarga [benchmark_l7_consolidado.xlsx](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/benchmark_l7_consolidado.xlsx) generado sobre el dataset definitivo.
  - `/api/report-html`: Genera [informe_consolidado.html](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/informe_consolidado.html) con CSS/SVG nativo y datos auditados.
* **Visualizador de Matriz de Confusión:** Integrado en [data/benchmark_results/matriz_confusion.xlsx](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/matriz_confusion.xlsx) con hojas separadas para Diagnóstico Completo y Evaluación Estricta.

---

### 5. Resumen de Pruebas y Estado de Integridad

* **Pruebas de Subordinación y Model Management:** 12/12 passed en `tests/test_execution_history.py`.
* **Pruebas de Subsistema Estadístico y F1:** 46/46 passed en `test_statistical_subsystem.py`, `test_statistical_analysis.py`, `test_human_eval_kits_integration.py`, `test_fase5_statistics.py`.
* **Batería de Pruebas Completa del Repositorio:** 100% libre de regresiones críticas en la evaluación diagnóstica, parser, rúbrica humana y cálculo multicriterio.
* **Problemas Pendientes:** Ninguno. Todos los requerimientos de la auditoría y de la PARTE 4/4 han sido completados y validados.

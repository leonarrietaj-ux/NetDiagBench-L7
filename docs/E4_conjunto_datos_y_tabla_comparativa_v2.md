# Entregable E4: Conjunto de Datos de Resultados y Tabla Comparativa Consolidada (v2)

**Proyecto de Grado:** "Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"  
**Universidad de Pamplona — Facultad de Ingenierías y Arquitectura (E.E.S.T.)**  
**Autor:** Juan David León Arrieta | **Director:** Mg. Richard Eliseo Mendoza Gáfaro  
**Versión:** 2.0.0 (Post-Auditoría Subsanación) | **Fecha:** Noviembre de 2026  

---

## 1. Descripción del Conjunto de Datos (Dataset Canónico de Evaluación)

El conjunto de datos crudo de evaluación multidimensional se almacena en [`data/benchmark_results/resultados.csv`](../data/benchmark_results/resultados.csv), comprendiendo un total de **162 corridas controladas y trazables** (3 modelos de lenguaje × 18 escenarios de falla de Capa 7 × 3 semillas deterministas).

### 1.1. Esquema de Registro Granular (67 Columnas Métricas, Telemetría y MLOps)

Cada fila del archivo `resultados.csv` corresponde a una prueba individual determinista, definida por el contrato Pydantic `BenchmarkTrialResultContract` e incluye 67 campos estructurados en bloques:
- **Identificación:** `scenario_id`, `model_id`, `seed`, `semilla`, `repetition_index`, `category`, `fault_class`.
- **Diagnóstico y Exactitud:** `is_root_cause_correct`, `is_component_correct`, `partial_match_score`, `evidence_backed`, `factual_accuracy_c6`, `root_cause`, `model_diagnosis_text`, `reasoning_text`, `parse_status`.
- **Rendimiento Temporal:** `ttft_ms`, `ttft_s`, `ttft_final_ms`, `tokens_per_sec`, `total_time_ms`, `tool_steps_count`, `context_truncated`, `reasoning_tokens`.
- **Recursos y Huella Energética:** `cpu_percent_avg`, `peak_ram_mb`, `ram_gb`, `energy_kwh`, `co2_emissions_kg`, `tokens_per_kwh`, `energy_measurement_type`.
- **Hardware Físico del Host:** `gpu_model_detected`, `vram_total_gb`, `vram_peak_gb`, `vram_declared_gb`, `vram_estimated_gb`, `vram_measurement_method`, `vram_measurement_valid`, `ram_total_gb`, `ram_available_gb`, `process_max_ram_gb`, `cpu_model`, `os_version`, `driver_version`, `cuda_version`.
- **Ponderación Multicriterio Unificada (40/20/20/20):** `puntaje_precision`, `puntaje_rubrica`, `puntaje_velocidad`, `puntaje_vram`, `puntaje_compuesto`, `elegibilidad`, `motivo_exclusion`.
- **Trazabilidad MLOps:** `host_hardware_fingerprint`, `created_at`, `timestamp`, `modelo_version`, `model_family`, `model_group`, `evaluator_version`, `ollama_version`, `execution_mode`, `engine_mode`, `git_commit_hash`, `git_dirty`, `container_image_digest`, `docker_version`, `rescore_commit`.

---

## 2. Tabla Comparativa Multidimensional Oficial

Evaluación consolidada sobre las 162 corridas experimentales ($N = 54$ por modelo):

| Modelo Evaluado | Precisión Diagnóstica | F1 Macro (18 clases) | Rúbrica Explicativa (0-5) | Tasa de Evidencia Técnica | Velocidad Decodificación | Latencia p50 (s) | Latencia p95 (s) | VRAM Física Medida | Elegibilidad Técnica (Umbral $\ge 70\%$) |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|
| **GLM-4-9B-Chat** | **88.89 %** (48/54) | **0.8832** | **4.13** / 5.0 | 92.6 % | 3.36 tok/s | 398.2 s | 430.1 s | *No disponible (GPU integrada)* | **ELEGIBLE** |
| **Qwen3-8B** | **85.19 %** (46/54) | **0.8302** | **4.07** / 5.0 | 88.9 % | 3.49 tok/s | 382.4 s | 415.8 s | *No disponible (GPU integrada)* | **ELEGIBLE** |
| **Phi-4-mini-instruct** | **59.26 %** (32/54) | **0.5583** | **3.54** / 5.0 | 81.5 % | **4.41 tok/s** | **175.4 s** | **192.3 s** | *No disponible (GPU integrada)* | **EXCLUIDO** *(Exactitud $< 70\%$)* |

---

## 3. Consideraciones Metodológicas de Auditoría

1. **Elegibilidad Global por Modelo:** El umbral de viabilidad técnica (70.0% de exactitud diagnóstica agregada) se aplica formalmente a nivel de modelo. Phi-4-mini-instruct (59.26%) queda excluido de la recomendación autónoma de ingeniería.
2. **Telemetría de VRAM en Hardware Integrado:** El banco de pruebas físico cuenta con GPU integrada AMD Radeon 610M (memoria compartida con la RAM del sistema, sin sensor dinámico NVML). Conforme a la auditoría, el pico de VRAM física se reporta como `null` (no disponible) y el peso normativo del 20% no se redistribuye artificialmente.
3. **F1 Macro Multiclase Canónico:** Calculado mediante `sklearn.metrics.f1_score` sobre las 18 clases normativas de falla, eliminando cualquier categoría artificial de sustitución (`"INCORRECTO"`).

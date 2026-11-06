# AUDITORÍA TÉCNICA INICIAL: SUBSANACIÓN NetDiagBench-L7 v1.0.0

**Fecha de emisión:** 5 de noviembre de 2026  
**Rama de trabajo:** `audit-fixes`  
**Proyecto:** NetDiagBench-L7 - Benchmark Reproducible para Diagnóstico de Fallas L7 con SLMs Locales  
**Equipo evaluador:** Auditoría de Calidad de Software, MLOps, Redes IP y Estadística Aplicada  

---

## 1. Resumen Ejecutivo de la Auditoría

Se realizó una inspección exhaustiva de la arquitectura del repositorio NetDiagBench-L7, abarcando los módulos de laboratorio (`src/layer1_lab/`), inferencia (`src/layer4_inference/`), orquestación ReAct (`src/layer5_orchestrator/`), evaluación y arnés (`src/layer7_evaluator/`), evaluación humana (`src/layer8_human_eval/`), configuraciones (`configs/`), escenarios (`scenarios/`), pruebas (`tests/`), datos (`data/`) y documentación técnica (`docs/`).

La auditoría identificó siete hallazgos críticos que comprometen la reproducibilidad, la coherencia de las ponderaciones normativas, la trazabilidad MLOps y el rigor estadístico de los resultados históricos del benchmark.

---

## 2. Matriz Detallada de los Siete Hallazgos Críticos

### Hallazgo 1: Inconsistencia y Discrepancia en el Puntaje Compuesto (Trade-Off)
- **Archivos involucrados:**
  - `src/layer7_evaluator/harness.py` (`finalize_trial_evaluation`, `generate_tradeoff_report`)
  - `src/layer7_evaluator/statistical_analysis.py` (`run_correlation_analysis`, `generate_correlation_report`)
- **Comportamiento actual:**
  - En `harness.py`: Se calculan ponderaciones 40% precisión, 20% rúbrica, 20% velocidad y 20% VRAM, pero el ranking general ordena antes de aplicar el filtro del 70%.
  - En `statistical_analysis.py`: Se calculan ponderaciones de 50% precisión, 30% rúbrica y 20% velocidad (excluyendo VRAM por considerarla estimada), discrepando totalmente de `harness.py`.
  - No se desglosan ni registran los campos independientes: puntaje de precisión, rúbrica, velocidad, VRAM, compuesto, elegibilidad y motivo de exclusión.
- **Evidencia del problema:**
  - `statistical_analysis.py` líneas 800-811:
    ```python
    comp = {
        "accuracy": round(0.50 * (m["accuracy_pct"] / 100.0), 4),
        "rubric": round(0.30 * (m["rubric"] / 5.0), 4),
        "speed": round(0.20 * (m["tokens_per_sec"] / max_tok_s), 4),
    }
    ```
  - `harness.py` línea 693-698 aplica 40/20/20/20. Los dos módulos entregan recomendaciones divergentes para el mismo dataset.
- **Corrección requerida:**
  - Unificar la fórmula exacta en ambos módulos:
    $$\text{Score} = 0.40 \times \text{Precisión}_{\text{norm}} + 0.20 \times \text{Rúbrica}_{\text{norm}} + 0.20 \times \text{Velocidad}_{\text{norm}} + 0.20 \times \text{EficienciaVRAM}_{\text{norm}}$$
  - Aplicar el umbral estricto del 70.0% de exactitud diagnóstica **antes** de construir el ranking de modelos elegibles.
  - Registrar en el esquema y en el dataset: `puntaje_precision`, `puntaje_rubrica`, `puntaje_velocidad`, `puntaje_vram`, `puntaje_compuesto`, `elegibilidad` (booleano) y `motivo_exclusion`.
  - Si falta alguna medición requerida para una corrida, prohibir el cálculo forzado y marcar como no elegible con motivo explícito.
- **Prueba de aceptación:**
  - Prueba unitaria e integración que verifique que un modelo con exactitud < 70% queda excluido de elegibilidad sin importar su velocidad o bajo consumo de VRAM, y que `harness.py` y `statistical_analysis.py` producen idéntico score compuesto a 4 decimales.

---

### Hallazgo 2: Persistencia Incompleta de la Detección de Hardware Físico Real
- **Archivos involucrados:**
  - `src/core/config.py` (`_load_hardware`, `HardwareConfig`)
  - `src/layer7_evaluator/harness.py` (`__init__`, `finalize_trial_evaluation`)
  - `src/core/contracts.py` (`ResultadoEvaluacionContract`)
- **Comportamiento actual:**
  - La aplicación se ejecuta en una máquina física real con CPU AMD (4 núcleos / 8 hilos), 13.8 GB de RAM física y GPU integrada AMD Radeon(TM) 610M.
  - Aunque `harness.py` construye un `host_hardware_fingerprint` con datos reales de `psutil` y `platform`, `HardwareConfig` en `config.py` tiene valores declarativos por defecto (`Reference-Workstation-8GB-GPU`, 8 GB VRAM, 32 GB RAM).
  - No se persisten como columnas estructuradas independientes los campos requeridos de hardware real.
- **Evidencia del problema:**
  - `config.py` línea 19:
    ```python
    class HardwareConfig(BaseModel):
        name: str = "Reference-Workstation-8GB-GPU"
        vram_gb: float = 8.0
    ```
  - `ResultadoEvaluacionContract` solo almacena `host_hardware_fingerprint` como cadena semiestructurada, sin campos dedicados para GPU real, VRAM total física, pico de VRAM, RAM disponible, RAM máxima del proceso, CPU, OS y versión de driver.
- **Corrección requerida:**
  - Conservar el detector físico real existente sin modificar su lógica ni inventar hardware de 8 GB / 32 GB.
  - Agregar al contrato `ResultadoEvaluacionContract` y a `resultados.csv`:
    - `gpu_model_detected`: Modelo real reportado por el sistema.
    - `vram_total_gb`: VRAM total física.
    - `vram_peak_gb`: Pico medido durante inferencia.
    - `ram_total_gb`: RAM total del sistema.
    - `ram_available_gb`: RAM libre disponible al inicio.
    - `process_max_ram_gb`: RAM máxima alcanzada por el proceso.
    - `cpu_model`: Identificación del procesador.
    - `os_version`: Sistema operativo exacto con build.
    - `driver_version`: Versión de driver del controlador de video.
- **Prueba de aceptación:**
  - Prueba automatizada que verifique que los valores registrados en cada ejecución coinciden con los del hardware físico detectado en tiempo de ejecución.

---

### Hallazgo 3: Medición de VRAM Obtenida Estáticamente sin Monitoreo Continuo
- **Archivos involucrados:**
  - `src/layer4_inference/engine.py` (`_query_live_vram_gb`, `infer`)
  - `src/layer7_evaluator/harness.py` (`finalize_trial_evaluation`)
- **Comportamiento actual:**
  - En inferencias emuladas o en simulación determinista, el pico de VRAM se toma frecuentemente de `approx_vram_gb` en `models.yaml` o de una consulta puntual al endpoint `/api/ps` de Ollama al finalizar la petición.
  - No se registra explícitamente el método de medición (`nvidia-smi`, `nvml`, `ollama_api_ps`, `declarative_profile`), ni un indicador booleano de validez de la medición.
- **Evidencia del problema:**
  - `src/layer4_inference/engine.py` línea 510:
    ```python
    live_vram = self._query_live_vram_gb(model_def.ollama_tag)
    vram_allocated = live_vram or model_def.approx_vram_gb
    ```
- **Corrección requerida:**
  - Implementar un monitor de inferencia que muestree VRAM real durante la llamada si se dispone de `nvidia-smi` o NVML, o mediante sondeo de `size_vram` en Ollama.
  - Registrar en cada corrida:
    - `vram_total_gb`: Total disponible en el dispositivo.
    - `vram_peak_gb`: Pico máximo alcanzado durante el procesamiento.
    - `vram_measurement_method`: `nvidia-smi` | `nvml` | `ollama_ps` | `static_profile`.
    - `vram_measurement_valid`: `True` si fue medido en vivo, `False` si fue estimación/declarado.
  - Mantener los valores declarativos de `models.yaml` en columna separada (`vram_declared_gb`).
- **Prueba de aceptación:**
  - Prueba unitaria donde una inferencia marque `vram_measurement_valid=True` solo si hubo sondeo efectivo, y conserve `vram_declared_gb` intacto sin confundir mediciones con estimaciones.

---

### Hallazgo 4: Mezcla de Dimensiones Operativas (Simulador vs. Emulado)
- **Archivos involucrados:**
  - `src/core/contracts.py` (`DiagnosticoFinalContract`, `ResultadoEvaluacionContract`)
  - `src/layer7_evaluator/harness.py` (`finalize_trial_evaluation`)
  - `data/benchmark_results/resultados.csv`
- **Comportamiento actual:**
  - Existe un único campo `execution_mode` que mezcla el entorno de red (`emulado` vs `sintetico_determinista`) con el motor de inferencia (`deterministic_simulator` vs `live_ollama`).
- **Evidencia del problema:**
  - En `resultados.csv`, el campo `execution_mode` contiene `sintetico_determinista` para 135 corridas y `emulado` para 27 corridas. No es posible distinguir de manera ortogonal si una corrida emulada en Docker utilizó inferencia real en Ollama o simulador.
- **Corrección requerida:**
  - Separar en dos campos ortogonales estrictos:
    1. `execution_mode`:
       - `emulated`: Escenario desplegado en contenedores de red Docker/Compose.
       - `synthetic_deterministic`: Escenario reproducido mediante inyección sintética de telemetría y logs.
    2. `engine_mode`:
       - `live_ollama`: Inferencia ejecutada contra el daemon local de Ollama en el puerto 11434.
       - `deterministic_simulator`: Inferencia generada mediante el motor determinista de alta fidelidad.
  - Actualizar contratos Pydantic, exportadores y trazabilidad.
- **Prueba de aceptación:**
  - Validación de esquema en `test_contracts.py` y `test_harness.py` que compruebe la presencia y valores válidos de ambos campos en todas las corridas.

---

### Hallazgo 5: Disparidad de Unidades de Medida en Métricas Técnicas
- **Archivos involucrados:**
  - `src/core/contracts.py`
  - `src/layer7_evaluator/harness.py`
  - `src/layer7_evaluator/statistical_analysis.py`
  - `src/layer6_interface/cli.py` y `web.py`
- **Comportamiento actual:**
  - TTFT se almacena en milisegundos (`ttft_ms`).
  - La RAM se almacena en megabytes (`peak_ram_mb`).
  - La eficiencia energética se reporta en algunos módulos como `tokens/Wh` y en otros como `tokens/kWh`.
- **Evidencia del problema:**
  - `harness.py` línea 680 reporta `{eff} tok/Wh`, mientras que la especificación requiere `tokens/kWh`.
  - `resultados.csv` tiene `ttft_ms` y `peak_ram_mb`, requiriéndose normalización a unidades del SI y convenciones estandarizadas.
- **Corrección requerida:**
  - Estandarizar la tabla canónica de unidades:
    - **TTFT:** segundos (`ttft_s`). Se conserva `ttft_ms` por retrocompatibilidad.
    - **Energía:** `energy_kwh` (kWh), con marca de `energy_measurement_type="estimada"` al no disponer de vatímetro físico.
    - **Eficiencia:** `tokens_per_kwh` (tokens/kWh).
    - **Velocidad:** `tokens_per_sec` (tokens/s).
    - **VRAM:** `vram_gb` (GB).
    - **RAM:** `ram_gb` (GB). Se conserva `peak_ram_mb` para auditoría de procesos.
- **Prueba de aceptación:**
  - Pruebas que validen que las columnas normalizadas existen y guardan la relación matemática exacta ($1\text{ kWh} = 1000\text{ Wh}$, $1\text{ s} = 1000\text{ ms}$, $1\text{ GB} = 1024\text{ MB}$).

---

### Hallazgo 6: Cobertura Incompleta en Conceptos de Expiración TLS y Riesgo de Falso Positivo en HTTP-503
- **Archivos involucrados:**
  - `configs/evaluator_concepts.yaml` (`TLS_EXPIRED_CERT`, `HTTP_503_SERVICE_UNAVAILABLE`)
  - `src/layer7_evaluator/metrics.py` (`check_root_cause_correct`)
- **Comportamiento actual:**
  - En `TLS_EXPIRED_CERT`, los términos se agrupan en modifiers que no capturan todas las variantes de registro de certificados vencidos en utilidades como `openssl x509 -enddate` o `curl`.
  - En `HTTP_503_SERVICE_UNAVAILABLE`, existe riesgo de que diagnósticos que mencionen problemas de transporte o certificados sean clasificados erróneamente sin verificar la saturación del backend upstream.
- **Evidencia del problema:**
  - Faltan términos canónicos explícitos de expiración: `expired`, `notAfter`, `not after`, `vencido`, `certificate has expired`, `certificado expirado`.
- **Corrección requerida:**
  - Incorporar en `configs/evaluator_concepts.yaml` para `TLS_EXPIRED_CERT`:
    - Términos exactos de expiración: `expired`, `notAfter`, `not after`, `vencido`, `certificate has expired`, `certificado expirado`.
  - Incorporar exclusión mutua en `HTTP_503_SERVICE_UNAVAILABLE`: agregar conceptos vecinos y términos de exclusión de TLS para evitar falsos positivos si el modelo atribuye erróneamente el 503 a un certificado vencido.
- **Prueba de aceptación:**
  - Pruebas positivas de clasificación semántica para diagnósticos de certificados vencidos en inglés y español.
  - Pruebas negativas que aseguren que un diagnóstico de certificado expirado falle en el escenario `HTTP-503-01`.

---

### Hallazgo 7: Calificación Indiscriminada de Sustentación Empírica (Criterio C6 y Regla S)
- **Archivos involucrados:**
  - `src/layer5_orchestrator/agent.py` (`_build_final_diagnosis`)
  - `src/layer7_evaluator/metrics.py` (`evaluate_explanation_rubric`)
- **Comportamiento actual:**
  - En `agent.py`, el campo `is_evidence_backed` se marca como `True` simplemente si `len(evidence_list) > 0`. La sola ejecución de una herramienta asigna sustentación empírica, sin validar si la salida respalda realmente la causa raíz o si pertenece al escenario.
- **Evidencia del problema:**
  - `agent.py` línea 467:
    ```python
    is_backed = bool(evidence_list and len(evidence_list) > 0) and not tool_blocked_penalty
    ```
- **Corrección requerida:**
  - Implementar una verificación rigurosa de evidencia sustentada:
    1. Confirmar que la herramienta realmente fue ejecutada con código de retorno exitoso ($0$).
    2. Confirmar que la salida contiene evidencia empírica verificable.
    3. Confirmar que pertenece a la evidencia mínima requerida (`minimum_required_evidence`) del escenario evaluado.
    4. Confirmar que respalda la causa raíz y no contradice el veredicto.
  - Integrar el criterio C6 de exactitud factual:
    - $C_6 = 2$: Total correspondencia factual entre afirmaciones y evidencias observadas.
    - $C_6 = 1$: Correspondencia parcial con omisiones menores.
    - $C_6 = 0$: Alucinación o contradicción factual con las salidas de red.
  - Asignar $S = \text{Sí}$ únicamente cuando exista respaldo factual comprobado y se cumpla la regla de la rúbrica aprobada.
- **Prueba de aceptación:**
  - Pruebas donde un diagnóstico con salida de herramienta no pertinente o contradictoria reciba $S = \text{No}$ y penalización en $C_6$.

---

## 3. Estado de la Trazabilidad y Evaluación Humana (Fases 3 y 6)

1. **Trazabilidad (`traza.jsonl`):**
   - Actualmente existen trazas dispersas en `data/runs/`. Se requiere consolidar el generador de `traza.jsonl` continuo con hashes SHA-256 de plantillas de prompt y validación estricta de esquema.
2. **Paquete de Evaluación Humana:**
   - Se ha integrado el paquete oficial `NetDiagBench_L7_paquete_evaluacion_humana.zip` en el directorio `docs/evaluacion_humana/`.
   - Se implementará el procedimiento con tres evaluadores: E1 y E2 independientes sobre las 54 corridas estratificadas y E3 como dirimente exclusivo de discrepancias post-concordancia.

---

## 4. Plan de Acción por Fases Siguientes

| Fase | Título | Acciones Principales |
|---|---|---|
| **Fase 2** | Corrección de los 7 Hallazgos Críticos | Modificar `contracts.py`, `harness.py`, `statistical_analysis.py`, `agent.py`, `metrics.py` y `evaluator_concepts.yaml`. |
| **Fase 3** | Trazabilidad MLOps | Crear generador y validador de `traza.jsonl`. |
| **Fase 4** | Matriz de 12 Modelos | Caracterizar contexto y RAM con `psutil`; exportar matriz Excel. |
| **Fase 5** | Estadística Rigurosa | Implementar F1 Macro (`scikit-learn`), Bootstrap percentil 1000 y corrección de valores $p$. |
| **Fase 6** | Evaluación Humana | Flujo completo E1/E2/E3 en `src/layer8_human_eval/` y `docs/evaluacion_humana/`. |
| **Fase 7** | Regeneración de Resultados | Ejecutar suite, actualizar CSV y libros Excel. |
| **Fase 8** | Paquete de Evidencias | Estructurar carpeta `entrega_tecnica/` con carpetas A a G. |
| **Fase 9** | Pruebas de Aceptación | Ejecución de todas las pruebas unitarias y de integración. |
| **Fase 10** | Informe Final | Elaborar `entrega_tecnica/INFORME_SUBSANACION.md`. |

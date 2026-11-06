# Diccionario de Datos del Dataset Consolidado (resultados_recalculados.csv)

El archivo `resultados_recalculados.csv` contiene 162 registros correspondientes a las corridas experimentales del benchmark. A continuación se documenta el esquema de campos auditado y normalizado:

| Columna | Tipo | Descripción | Rango / Valores Válidos |
|---|---|---|---|
| `scenario_id` | str | Identificador único del escenario | `DNS-NXD-01` a `TLS-SNI-01` |
| `model_id` | str | Identificador del modelo SLM | `qwen3-8b`, `glm-4-9b-chat`, `phi-4-mini-instruct` |
| `seed` | int | Semilla de reproducibilidad | `42`, `1337`, `2026` |
| `repetition_index` | int | Índice de repetición | `1` |
| `category` | str | Categoría del servicio | `DNS`, `HTTP_WEB`, `API_GATEWAY`, `TLS` |
| `fault_class` | str | Taxonomía de la falla L7 | 13 clases oficiales (RFC) |
| `is_root_cause_correct` | bool | Causa raíz correcta según evaluador normativo | `True` / `False` |
| `is_component_correct` | bool | Componente afectado aislado correctamente | `True` / `False` |
| `partial_match_score` | float | Coincidencia parcial continua | `0.0000` a `1.0000` |
| `evidence_backed` | bool | Sustentado en evidencia empírica válida | `True` / `False` |
| `ttft_ms` | float | Tiempo al primer token en milisegundos | $\ge 0.0$ |
| `ttft_s` | float | TTFT normalizado en segundos | $\ge 0.0$ |
| `tokens_per_sec` | float | Velocidad de decodificación en tok/s | $\ge 0.0$ |
| `total_time_ms` | float | Tiempo total de inferencia y orquestación | $\ge 0.0$ |
| `tool_steps_count` | int | Número de herramientas invocadas | $\ge 0$ |
| `peak_ram_mb` | float | RAM máxima alcanzada en MB | $\ge 0.0$ |
| `ram_gb` | float | RAM del proceso en GB | $\ge 0.0$ |
| `peak_vram_gb` | float | VRAM consumida o declarada en GB | $\ge 0.0$ |
| `energy_kwh` | float | Energía estimada mediante modelo multicomponente | kWh |
| `tokens_per_kwh` | float | Eficiencia energética en tokens/kWh | tok/kWh |
| `rubric_score` | float | Calificación en rúbrica de explicación | `0.0` a `5.0` |
| `factual_accuracy_c6` | int | Exactitud factual de la evidencia técnica (C6) | `0` (nula), `1` (parcial), `2` (plena) |
| `execution_mode` | str | Modalidad del entorno de red | `sintetico_determinista` o `emulado` |
| `engine_mode` | str | Motor de inferencia utilizado | `live_ollama` o `deterministic_simulator` |
| `gpu_model_detected` | str | GPU real detectada en la estación host | `AMD Radeon(TM) 610M` |
| `puntaje_precision` | float | Ponderación de precisión en puntaje compuesto (40%) | `0.0` a `0.40` |
| `puntaje_rubrica` | float | Ponderación de rúbrica en puntaje compuesto (20%) | `0.0` a `0.20` |
| `puntaje_velocidad` | float | Ponderación de velocidad en puntaje compuesto (20%) | `0.0` a `0.20` |
| `puntaje_vram` | float | Ponderación de eficiencia VRAM en compuesto (20%) | `0.0` a `0.20` |
| `puntaje_compuesto` | float | Score multicriterio consolidado 40/20/20/20 | `0.0` a `1.0` |
| `elegibilidad` | bool | Elegibilidad bajo umbral del 70% de exactitud | `True` / `False` |

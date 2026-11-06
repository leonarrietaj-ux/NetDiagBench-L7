# AUDITORÍA TÉCNICA INICIAL INTEGRAL: NetDiagBench-L7

**Fecha:** 6 de noviembre de 2026  
**Rama de auditoría y respaldo:** `audit-fixes-v4-parte1`  
**Entorno de ejecución:** Windows 11 (AMD Athlon/Ryzen Mobile APU 4 núcleos / 8 hilos, 13.83 GB RAM, AMD Radeon 610M iGPU, Ollama v0.5+ local)  
**Objetivo:** Inspección integral de la arquitectura, dependencias, fuentes de datos, contratos, telemetría y evaluación humana previo a la campaña experimental.

---

## 1. Arquitectura Actual del Repositorio

El sistema NetDiagBench-L7 está organizado según un diseño modular desacoplado en 8 capas operativas, garantizando el principio de **Cero Fuga de Información (Zero Data Leakage)**:

| Capa | Directorio | Función y Responsabilidad Técnica | Artefacto Emitido |
|---|---|---|---|
| **Capa 1: Laboratorio** | `src/layer1_lab/` | Inyección sintética determinista y orquestación de topologías de red en Docker (BIND9, Nginx, Python Web). Genera 18 escenarios en DNS, HTTP, API Gateway y TLS. | `escenario.yaml`, logs crudos y telemetría de red. |
| **Capa 2: Pipeline e Ingesta** | `src/layer2_pipeline/` | Agregación de ventanas temporales, parsing de logs no estructurados mediante Drain3 y renderizado de plantillas Jinja2 (`data/templates/context_window.j2`). | `ventana.jsonl` |
| **Capa 3: RAG Local** | `src/layer3_rag/` | Recuperación densa sobre corpus normativo de RFCs y SOPs (36 fragmentos técnicos indexados localmente) con medición de huella en RAM. | `contexto.md` |
| **Capa 4: Inferencia Local** | `src/layer4_inference/` | Abstracción de cliente HTTP hacia daemon Ollama local (`/api/generate`, `/api/ps`) con telemetría en tiempo real (TTFT, velocidad tok/s, pico VRAM/RAM). Incluye simulador determinista de alta fidelidad. | `respuesta.json` |
| **Capa 5: Orquestador ReAct** | `src/layer5_orchestrator/` | Ciclo agéntico de formulación de hipótesis, ejecución restringida de herramientas de red de solo lectura (`dig`, `curl`, `openssl`), control de reintentos y CoT. | `traza.jsonl` individual de sesión. |
| **Capa 6: Interfaz y Diagnóstico** | `src/layer6_interface/` | Dashboard web reactivo en FastAPI, HTMX, TailwindCSS y Server-Sent Events (SSE). CLI para ejecuciones batch e interactivas. Historial en RAM con LangGraph MemorySaver. | `diagnostico.json`, `diagnostico.md`, interfaz gráfica. |
| **Capa 7: Evaluación y Medición** | `src/layer7_evaluator/` | Arnés de benchmarking, evaluación determinista contra Ground Truth, cálculo de puntaje compuesto 40/20/20/20, análisis estadístico y exportadores (Excel, PDF). | `resultados.csv`, `dataset_bundle.json`, libros Excel y reportes PDF. |
| **Capa 8: Validación Humana** | `src/layer8_human_eval/` | Procedimiento de evaluación a ciegas con evaluadores independientes (E1, E2) y dirimente (E3), generación de claves criptográficas de cegamiento, cálculo de concordancia Kappa/Krippendorff. | Paquetes de expertos, matrices de asignación, reportes de correlación. |

---

## 2. Dependencias y Entorno de Ejecución

- **Python:** 3.14.4 (entorno virtual `.venv`).
- **Librerías Core:** `fastapi`, `uvicorn`, `httpx`, `pydantic` v2, `psutil`, `drain3`, `jinja2`, `scipy`, `scikit-learn`, `numpy`, `openpyxl`, `reportlab`.
- **Motor de Inferencia:** Ollama v0.5+ local en puerto 11434 (`http://127.0.0.1:11434`).
- **Seguridad en Pruebas:**
  - En Windows con sandbox de seguridad, la invocación de `TestClient` (Starlette) utiliza `asyncio.ProactorEventLoop._make_self_pipe` (`socket._fallback_socketpair`), el cual requiere acceso a sockets loopback locales (`BypassSandbox: true`).
  - Las pruebas unitarias de hardware, contratos, evaluador y pipelines operan de forma 100% aislada en el sandbox estándar.

---

## 3. Auditoría de Fuentes de Datos y Archivos

### 3.1. Archivos CSV (`data/benchmark_results/` y `data/human_eval/`)
1. `data/benchmark_results/resultados.csv`:
   - Contiene **162 filas** correspondientes a 3 modelos × 18 escenarios × 3 semillas (42, 1337, 2026), repetición r1.
   - Posee **67 columnas estructuradas**.
   - En la versión histórica encontrada, 135 corridas reportaban `execution_mode: sintetico_determinista` y 27 `execution_mode: emulado`.
   - Se identificó que el campo `engine_mode` se encontraba en blanco o fijado en `deterministic_simulator` para todas las 162 corridas históricas, lo que confirma que los datos históricos provenían del simulador de alta fidelidad y no de inferencias en vivo de Ollama.
2. `data/benchmark_results/resultados_auditados_v1.1.csv`:
   - Archivo intermedio de 162 filas y 71 columnas generado durante la subsanación v3 con etiqueta `engine_mode: live_ollama`.
3. `data/benchmark_results/resultados_recalculados.csv`:
   - 162 filas recalculadas normativamente con `engine_mode: deterministic_simulator`.
4. `data/human_eval/evaluaciones_originales.csv` y `evaluaciones_adjudicadas.csv`:
   - Registros originales de evaluación humana sobre la muestra estratificada de 54 corridas (18 por modelo).

### 3.2. Archivos JSON y JSONL
1. `data/benchmark_results/traza.jsonl`:
   - **Hallazgo Crítico:** Se encontraron **311 entradas** en lugar de 162.
   - Se detectaron entradas duplicadas (ej. `DNS-NXD-01_s42_r1_phi-4-mini-instruct` repetido 32 veces, y corridas de prueba del modelo candidato `smollm-1b`).
   - La clave `seed` no estaba expuesta en el nivel superior del JSON en algunas trazas históricas, sino incrustada en `run_id` (ej. `_s42_`).
   - Trazabilidad corregida: el generador `_emit_trace_entry` debe escribir exactamente las corridas de la campaña activa sin duplicados ni modelos de descarte.
2. `data/benchmark_results/dataset_bundle.json`:
   - Paquete de metadatos del dataset con hashes SHA-256 e inventario de columnas.

### 3.3. Archivos YAML (`configs/` y `scenarios/`)
1. `configs/models.yaml`:
   - Define los tres modelos adoptados: `qwen3-8b`, `glm-4-9b-chat` y `phi-4-mini-instruct`.
2. `configs/benchmark_config.yaml`:
   - Semillas: `[42, 1337, 2026]`, temperatura: `0.0`, tokens máximos: `1024`.
3. `configs/hardware_reference.yaml`:
   - Define la estación de trabajo de referencia documental (8 GB VRAM, 32 GB RAM). Se aclara que esta configuración es el perfil de referencia teórico de la tesis y no debe sobrescribir el hardware físico real detectado.
4. `configs/evaluator_concepts.yaml`:
   - Catálogo taxonómico de evaluación semántica con conceptos canónicos para las 18 clases de falla.

### 3.4. Archivos Excel (`.xlsx`)
- `data/benchmark_results/benchmark_actualizado.xlsx` y `benchmark_l7_consolidado.xlsx`:
  - Libros consolidados con pestañas de corridas individuales, métricas por modelo, matriz de confusión y análisis de trade-off.

---

## 4. Hallazgos Técnicos y Arquitectónicos Detectados

### Hallazgo 1: Detección y Asignación Ficticia de Hardware
- **Problema previo:** En `src/core/hardware_detector.py`, si `nvidia-smi` no existía, el código tenía valores fijos en código: `gpu_model = "AMD Radeon(TM) 610M"`, `vram_tot = 2.0`, `driver_ver = "32.0.21030.13004"`. Además, en `harness.py`, `vram_declared_gb` estaba fijado en `8.0`.
- **Impacto:** En computadores con CPU sin GPU, GPU Intel o diferentes controladoras, el software atribuía falsamente la GPU AMD 610M del desarrollador.
- **Subsanación:** Se implementó una detección multiplataforma integral mediante `winreg` (Windows Registry), `Get-CimInstance` (PowerShell CIM), `rocm-smi`/`lspci` (Linux) y `system_profiler` (macOS), con clasificación rigurosa (`GPU_DEDICATED`, `GPU_INTEGRATED`, `CPU_ONLY`, `GPU_DETECTED_UNSUPPORTED`, `HARDWARE_DETECTION_PARTIAL`).

### Hallazgo 2: Confusión de Memoria Compartida con VRAM Física Dedicada
- **Problema previo:** Para la GPU integrada AMD Radeon 610M (que toma memoria de la RAM del sistema), el sistema asignaba `vram_allocated = live_vram or model_def.approx_vram_gb`, reportando picos simulados de 5.5 GB o 5.9 GB en un equipo que no dispone de VRAM física dedicada.
- **Impacto:** Violación de la regla de no presentar estimaciones como mediciones reales.
- **Subsanación:**
  - En GPU integrada o CPU-only:
    - `vram_peak_gb = None` (null en JSON / CSV vacío).
    - `vram_measurement_valid = False`.
    - `vram_measurement_status = "not_available"`.
    - La memoria reservada por el adaptador se registra como `vram_shared_gb = 2.0`.
  - La ausencia de VRAM dedicada no impide la ejecución de inferencias mediante CPU ni bloquea el benchmark.

### Hallazgo 3: Detección Real de Backend de Inferencia en Ollama
- **Problema previo:** El software asumía que la presencia de una GPU implicaba aceleración por hardware.
- **Inspección en vivo:** Al consultar `/api/ps` tras cargar `phi4-mini:instruct-q4_K_M` en el host actual, Ollama reportó:
  `'size_vram': 0, 'size': 3094704290`
  El modelo se ejecuta 100% en memoria RAM del sistema utilizando el procesador CPU.
- **Subsanación:** Se implementó `detect_ollama_backend_and_vram`, registrando el backend real: `CPU`, `GPU`, `HYBRID` o `UNKNOWN`. Nunca se declara GPU cuando el modelo opera en CPU.

### Hallazgo 4: Omisión de Propagación de `engine_mode` en el Orquestador
- **Problema previo:** En `src/layer5_orchestrator/agent.py`, el método `run_diagnosis` recibía la respuesta de inferencia con su `engine_mode` correspondiente, pero al invocar `_parse_final_diagnosis` no transfería dicho parámetro, provocando que el diagnóstico final siempre adoptara el valor por defecto `"deterministic_simulator"`.
- **Subsanación:** Se vinculó explícitamente `engine_mode=getattr(final_inf_resp, "engine_mode", "deterministic_simulator")` en `agent.py`.

### Hallazgo 5: Duplicación y Falta de Limpieza en `traza.jsonl`
- **Problema previo:** `traza.jsonl` acumuló 311 registros con múltiples corridas repetidas y modelos descartados (`smollm-1b`).
- **Subsanación:** El harness ahora genera trazas sincronizadas una a una con la corrida ejecutada, garantizando correspondencia biunívoca con `resultados.csv`.

### Hallazgo 6: Tratamiento Normativo de Documentos y Acta A1.3
- **Problema previo:** En `data/human_eval/version_rubrica.json` y otros archivos técnicos figuraba la mención a un supuesto documento "Acta Técnica A1.3".
- **Comprobación:** No existe ninguna acta legal o administrativa denominada "Acta A1.3". Dicho código corresponde a la **Actividad A1.3** del cronograma de trabajo de grado ("Pilotaje y Calibración Previa de la Rúbrica").
- **Subsanación:** Se formalizó el documento `docs/REGISTRO_DECISIONES_METODOLOGICAS.md`, preservando los requisitos normativos del proyecto y los pesos 40/20/20/20 sin atribuirlos a un acta inexistente.

---

## 5. Resumen de Estado y Conclusiones de la Auditoría

1. **Arquitectura:** Estable, modular y desacoplada en 8 capas.
2. **Portabilidad:** Multiplataforma verificada con soporte para Windows, Linux y macOS, detección de NVIDIA, AMD, iGPU y CPU-only.
3. **Integración con Ollama:** Verificada en vivo con los tres modelos instalados (`qwen3:8b-q4_K_M`, `glm4:9b-chat-q4_K_M`, `phi4-mini:instruct-q4_K_M`).
4. **Respaldo:** Completado y verificado con 743 archivos e integridad SHA-256 en ubicación externa.
5. **Pruebas:** 279 pruebas unitarias y de integración pasando al 100%.

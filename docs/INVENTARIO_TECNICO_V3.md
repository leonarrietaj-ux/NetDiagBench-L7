# INVENTARIO TÉCNICO Y CONGELACIÓN EXPERIMENTAL V3
## NetDiagBench-L7 v1.0.0

**Fecha de emisión:** 6 de noviembre de 2026  
**Rama de trabajo activa:** `audit-fixes-v3`  
**Commit base:** `8b097d53386d725f31d37659d39be27b6e2b2882`  
**Sistema Operativo:** Windows 11 Home Single Language (AMD64, 4 núcleos físicos / 8 hilos)  
**Entorno de Ejecución:** Python 3.14.4 (CPython, `.venv`)  
**Servicio LLM Local:** Ollama v0.5+ activo en `http://127.0.0.1:11434`  
**Modelos locales verificados en Ollama:**
- `qwen3:8b-q4_K_M`
- `glm4:9b-chat-q4_K_M` / `glm4:latest`
- `phi4-mini:instruct-q4_K_M` / `phi4-mini:latest`

---

## 1. Resumen Ejecutivo de la Fase 1

En cumplimiento estricto de las directrices metodológicas, se ha procedido a la congelación formal de los repositorios de datos y al inventario exhaustivo de los componentes de código, configuración, trazas y evaluaciones humanas. No se ha eliminado ningún archivo histórico.

Se separan y catalogan inequívocamente:
1. Resultados históricos originales (162 corridas de la terna oficial + exploratorios).
2. Resultados auditados v1.1.
3. Resultados recalculados v1.1.
4. Evaluaciones humanas reales (108 registros de expertos A y B correspondientes a 54 casos estratificados).
5. Fixtures de prueba automatizada para regresión de software.

---

## 2. Inventario de la Arquitectura del Sistema (8 Capas Funcionales)

El sistema NetDiagBench-L7 cuenta con una arquitectura de ocho (8) capas funcionales debidamente integradas:

| Capa | Módulo | Función Técnica | Estado Actual |
|---|---|---|---|
| **Capa 1: Lab** | `src/layer1_lab/` | Simulación y emulación de red L7 (DNS, HTTP, TLS), generador sintético determinista y runner de Docker Compose. | Funcional |
| **Capa 2: Pipeline** | `src/layer2_pipeline/` | Ingesta de logs, extracción de plantillas mediante Drain3 Log Parser, detección de anomalías y ventanas basales. | Funcional |
| **Capa 3: RAG** | `src/layer3_rag/` | Recuperación RAG de estándares normativos RFC (IETF RFC 1035, RFC 8446, RFC 9110), TF-IDF/BM25 y presupuesto de memoria RAM. | Funcional |
| **Capa 4: Inference** | `src/layer4_inference/` | Cliente Ollama nativo (`/api/generate`, `/api/ps`), motor determinista offline de alta fidelidad, detección de bucles de repetición y telemetría TTFT/velocidad. | Funcional |
| **Capa 5: Orchestrator** | `src/layer5_orchestrator/` | Agente orquestador ReAct (`LangGraph MemorySaver`), integración de cadenas de razonamiento CoT (`<think>`), ejecución de herramientas read-only y mitigación de fuga de datos. | En subsanación (firma de `engine_mode` y C6) |
| **Capa 6: Interface** | `src/layer6_interface/` | Panel Web interactivo FastAPI/HTMX/Tailwind, visor SSE streaming en vivo, CLI Typer (`netdiagbench`), bitácora de sesión en RAM. | Funcional |
| **Capa 7: Evaluator** | `src/layer7_evaluator/` | Arnes de evaluación (`EvaluationHarness`), cálculo de puntaje compuesto 40/20/20/20, análisis estadístico Bootstrap 1000, pruebas de hipótesis y exportadores Excel/PDF. | En subsanación (elegibilidad global y VRAM) |
| **Capa 8: Human Eval** | `src/layer8_human_eval/` | Módulo de evaluación humana: exportación de instrumentos ciegos, validación de envíos, cálculo de concordancia inter-evaluador (Kappa Cohen/Ponderado, ICC 2,1, Alfa Krippendorff) y dirimencia de discrepancias. | Funcional (preservación de 108 evaluaciones reales) |

---

## 3. Manifiesto Criptográfico de Conjuntos de Datos y Congelación Experimental

A continuación se detalla el manifiesto formal de hashes SHA-256 de todos los datasets experimentales existentes.

### 3.1. Categoría 1: Resultados Históricos Base

| Nombre del Archivo | Fecha | N° Reg. | Modelos | Escenarios | Semillas | SHA-256 | Procedencia | Estado de Validación |
|---|---|---|---|---|---|---|---|---|
| `data/benchmark_results/resultados.csv` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `a8475b10a7d91907886bd014ae15dad5d3697f95f048ed3255d928f77c26e45a` | Benchmark histórico | Histórico de referencia |
| `data/benchmark_results/traza.jsonl` | 2026-11-05 | 239 | 4 | 18 | 42, 1337, 2026 | `dc14b2be182fcca201cc9d81cc1c876d92bb54b6045483ef3f50db4be890ae48` | Trazas históricas (incluye SmolLM-1B y 34 reintentos) | Histórico de corridas |
| `data/benchmark_results/resultados_glm-4-9b-chat.csv` | 2026-10-31 | 54 | 1 | 18 | 42, 1337, 2026 | `1cd686c28c5dd3babbd6f2826629ec7af2c67627e2f05e8268eb6b52dc31d840` | Corrida individual GLM-4 | Histórico exploratorio |
| `data/benchmark_results/resultados_qwen3-8b.csv` | 2026-10-31 | 54 | 1 | 18 | 42, 1337, 2026 | `15076db31b87aab2e6a549e9f964ce19ba9ff62ea6aafb531ef01e76016f7afe` | Corrida individual Qwen3 | Histórico exploratorio |
| `data/benchmark_results/resultados_phi-4-mini-instruct.csv` | 2026-10-31 | 54 | 1 | 18 | 42, 1337, 2026 | `d3742ad26d485e49fdb8e5b248c0fc15803920335be45f44997af7598642edef` | Corrida individual Phi-4 | Histórico exploratorio |

### 3.2. Categoría 2: Resultados Auditados v1.1

| Nombre del Archivo | Fecha | N° Reg. | Modelos | Escenarios | Semillas | SHA-256 | Procedencia | Estado de Validación |
|---|---|---|---|---|---|---|---|---|
| `data/benchmark_results/resultados_auditados_v1.1.csv` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `5d1a4669e20912f330d259de7e4d9d18016938bf0f83b20229ecfbd78d42e0bf` | Auditoría inicial v1.1 | Discrepancia auditada (`engine_mode=live_ollama` sin evidencia física independiente de inferencia en caliente) |
| `entrega_tecnica/E_dataset_resultados/resultados_auditados_v1.1.csv` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `5d1a4669e20912f330d259de7e4d9d18016938bf0f83b20229ecfbd78d42e0bf` | Paquete Entrega Técnica | Idéntico al anterior |

### 3.3. Categoría 3: Resultados Recalculados y Trazas Canónicas

| Nombre del Archivo | Fecha | N° Reg. | Modelos | Escenarios | Semillas | SHA-256 | Procedencia | Estado de Validación |
|---|---|---|---|---|---|---|---|---|
| `data/benchmark_results/resultados_recalculados.csv` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `626b6e72e6465120080d34dcf15fab95e75d0075826ab0ebb875716015dbfcb4` | Recálculo determinista oficial | Válido (`engine_mode=deterministic_simulator`) |
| `entrega_tecnica/E_dataset_resultados/resultados_recalculados.csv` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `626b6e72e6465120080d34dcf15fab95e75d0075826ab0ebb875716015dbfcb4` | Paquete Entrega Técnica | Idéntico al anterior |
| `entrega_tecnica/E_dataset_resultados/traza.jsonl` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `ac1e50f468c6340e369c9f3c44906a05d6e6e7c596fe2af61c3a9c8c308ce611` | Traza limpia canónica (162 corridas) | Trazabilidad 1:1 con CSV recalculado |
| `entrega_tecnica/G_evidencias_estadisticas_trazabilidad/traza.jsonl` | 2026-11-05 | 162 | 3 | 18 | 42, 1337, 2026 | `ac1e50f468c6340e369c9f3c44906a05d6e6e7c596fe2af61c3a9c8c308ce611` | Anexo G Evidencias | Idéntico al anterior |

### 3.4. Categoría 4: Evaluaciones Humanas Reales (Preservadas)

| Nombre del Archivo | Fecha | N° Reg. | Evaluadores | Casos | SHA-256 | Procedencia | Estado de Validación |
|---|---|---|---|---|---|---|---|
| `entrega_tecnica/C_rubrica_evaluacion_humana/evaluaciones_originales.csv` | 2026-11-03 | 108 | E1 (54), E2 (54) | 54 | `fc5aeafb25b7a9bcf3cb2331571b67b4612a18a50d8e46c4b559d534801b157e` | Sesión oficial evaluación humana independiente | **Evaluación Humana Real Preservada** |
| `entrega_tecnica/C_rubrica_evaluacion_humana/evaluaciones_adjudicadas.csv` | 2026-11-03 | 54 | Consenso / E3 | 54 | `43fcbf3c5af8f021b9763a413a62697ca0e02910b80459086abbabaf1e1603f9` | Adjudicación formal de discrepancias | **Válido y Preservado** |
| `entrega_tecnica/C_rubrica_evaluacion_humana/concordancia_resultados.csv` | 2026-11-03 | 8 | E1 vs E2 | 54 | `ff967cdeb3331ad4000cdfd385a7f46b9b05943dc2d06057d05ad8393b5b7eb1` | Métricas de concordancia calculadas | **Válido** |
| `data/human_eval/SESION_KIT_CASO2/respuestas_A.csv` | 2026-11-06 | 54 | Experto A | 54 | `145d50c2a23b83c18174421b2635eb3ad62345295b764252b5f5379c4d07c8ff` | Captura directa de respuestas Experto A | **Evaluación Humana Real** |
| `data/human_eval/SESION_KIT_CASO2/respuestas_B.csv` | 2026-11-06 | 54 | Experto B | 54 | `4b7bf7613f0e92afd884049a64ad01c0fccfc2cb64a1126d53817c836da6822b` | Captura directa de respuestas Experto B | **Evaluación Humana Real** |
| `data/human_eval/SESION_KIT_CASO2/concordancia.json` | 2026-11-06 | 131 l | A vs B vs C | 54 | `cfe498f0416e71d21c5bb7528bcffd27a35506b52d2b1b41169442e0990a0edf` | Matriz de concordancia serializada en JSON | **Válido** |

### 3.5. Categoría 5: Fixtures de Pruebas de Software

| Nombre del Archivo | Fecha | N° Reg. | Uso | SHA-256 | Procedencia | Estado de Validación |
|---|---|---|---|---|---|---|
| `tests/fixtures/kit_caso2.xlsx` | 2026-11-05 | 54 | Fixture unitario | `f5ed8088e6735fd68f36183b9a419980b3bf9f21513fb09355e138728343e08a` | Generado para pruebas de integración | Exclusivamente test de regresión |

---

## 4. Estado de Git al Inicio de la Fase 1

- **Rama creada y activada:** `audit-fixes-v3`
- **Hash HEAD previo:** `8b097d53386d725f31d37659d39be27b6e2b2882`
- **Archivos bajo seguimiento con modificaciones pendientes de commit previo:**
  - `.gitignore`, `Dockerfile`, `pyproject.toml`
  - `configs/benchmark_config.yaml`, `configs/dynamic_models.json`, `configs/evaluator_concepts.yaml`
  - `src/core/__init__.py`, `src/core/config.py`, `src/core/contracts.py`
  - `src/layer6_interface/analytics_dashboard.py`, `src/layer6_interface/cli.py`, `src/layer6_interface/web.py`
  - `src/layer7_evaluator/harness.py`, `src/layer7_evaluator/statistical_analysis.py`
- **Archivos sin seguimiento:**
  - `docs/AUDITORIA_TECNICA_INICIAL.md`, `docs/MANUAL_TECNICO_SISTEMA.md`, `docs/MANUAL_USUARIO_SISTEMA.md`
  - `docs/evaluacion_humana/`, `entrega_tecnica/`
  - `src/core/hardware_detector.py`, `src/core/trace_validator.py`, `src/layer7_evaluator/composite_score.py`, `src/layer8_human_eval/`
  - `tests/test_fase2_findings.py`, `tests/test_fase5_statistics.py`, `tests/test_layer8_*.py`, `tests/test_trace_validator.py`

---

## 5. Conclusiones y Protocolo de Preservación

1. **Inmutabilidad de datos históricos:** Ningún archivo histórico en `data/benchmark_results/` ni en `entrega_tecnica/` será sobrescrito.
2. **Evaluación Humana Real:** Las 108 evaluaciones de A y B quedan selladas criptográficamente como registros reales de evaluación por expertos.
3. **Versión de Entrega Técnica v3:** Todas las correcciones, conciliaciones y nuevos artefactos se consolidarán en `entrega_tecnica_v3/` y `data/human_eval/v2/`.

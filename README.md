# NetDiagBench-L7: Benchmark Reproducible para Diagnóstico de Fallas L7 con SLMs Locales

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Execution: 100% Local](https://img.shields.io/badge/Execution-100%25%20Local-purple.svg)]()

> **Proyecto de Grado - Universidad de Pamplona**  
> **Facultad de Ingenierías y Arquitectura - Departamento E.E.S.T.**  
> **Autor:** Juan David León Arrieta (`juan.leon22@unipamplona.edu.co`)  
> **Director:** Mg. Richard Eliseo Mendoza Gáfaro  

---

## 1. Constitución del Proyecto (Restricciones Inquebrantables)

1. **Privacidad y Ejecución 100% Local:** Prohibido el uso de APIs externas (OpenAI, Anthropic, etc.). Ningún dato o traza de red sale a Internet durante las pruebas.
2. **Inferencia local y recursos:**
   - Los modelos se ejecutan localmente con Ollama; no se requieren APIs de inferencia externas.
   - La cuantización de referencia es **GGUF Q4_K_M**. El consumo y el tiempo dependen del modelo y del hardware disponible.
   - La campaña publicada se ejecutó en CPU; no se midió VRAM dedicada.
3. **Terna de Modelos de Evaluación:**
   - `Qwen3-8B` (8.2B, Apache 2.0, modo razonamiento conmutable y tool calling nativo).
   - `GLM-4-9B-Chat` (9.0B, GLM-4 License, 81% en Berkeley Function Calling, familia independiente).
   - `Phi-4-mini-instruct` (3.8B, MIT, extremo inferior del eje de parámetros).
4. **Dominio de Fallas L7 sobre IP:** 18 escenarios de diagnóstico en DNS, HTTP/API y TLS. Incluye escenarios emulados en contenedores y escenarios sintéticos deterministas.
5. **Reproducibilidad:** Semillas fijas (`[42, 1337, 2026]`) y una corrida por cada combinación de modelo, escenario y semilla en la campaña publicada (162 corridas en total).
6. **Seguridad y Solo Lectura:** El agente orquestador opera herramientas de diagnóstico de red (`dig`, `curl`, `openssl`, Prometheus) en modo **ESTRICTAMENTE DE SOLO LECTURA**.

---

## 2. Arquitectura de Flujo y Contratos (Capas 1 a 8)

El sistema opera desacoplado en 8 capas funcionales mediante contratos tipados de datos (`pydantic`):

```mermaid
graph TD
    subgraph L1["Capa 1: Laboratorio (ScenarioLabAgent)"]
        CLAB[containerlab / BIND9 / Nginx] -->|escenario.yaml + Raw Logs| L2
    end

    subgraph L2["Capa 2: Preproceso (DataPipelineAgent)"]
        FB[Fluent Bit + Prometheus + Drain3 + Jinja2] -->|ventana.jsonl| L3
    end

    subgraph L3["Capa 3: RAG (RAGKnowledgeAgent)"]
        BM25[Recuperación Léxica Acotada BM25 <= 0.05 MB RAM] -->|contexto.md| L4
    end

    subgraph L4["Capa 4: Inferencia Local (InferenceEngineAgent)"]
        OLLAMA[Ollama / llama.cpp Q4_K_M] -->|respuesta.json + Telemetría| L5
    end

    subgraph L5["Capa 5: Orquestación (DiagnosticOrchestratorAgent)"]
        LG[LangGraph StateGraph + Tools Read-Only: dig, curl, openssl] -->|traza.jsonl| L6
    end

    subgraph L6["Capa 6: Interfaz (InterfaceCLIAgent)"]
        CLI[Typer CLI Batch & FastAPI / HTMX Dashboard] -->|diagnostico.json / .md| L7
    end

    subgraph L7["Capa 7: Evaluación y MLOps (BenchmarkEvaluatorAgent)"]
        EVAL[psutil, Telemetría Hardware, Latencia p50/p95, Kruskal-Wallis, Friedman] --> CSV[resultados.csv / traza.jsonl]
    end

    subgraph L8["Capa 8: Evaluación Humana (HumanValidationAgent)"]
        HUMAN[Instrumentos de evaluación y análisis de concordancia] --> HRES[Artefactos de evaluación]
    end

    CSV -->|Muestra de validación| L8
```

### Contratos de Intercambio de Artefactos

| Capa | Nombre del Agente | Artefacto Emitido | Herramienta / Estándar | Recurso Clave |
|---|---|---|---|---|
| **1. Laboratorio** | `ScenarioLabAgent` | `escenario.yaml` + Logs | containerlab, BIND9, Nginx, tc netem | CPU / Contenedores |
| **2. Preproceso** | `DataPipelineAgent` | `ventana.jsonl` | Drain3, Fluent Bit, Jinja2 | CPU / RAM |
| **3. RAG** | `RAGKnowledgeAgent` | `contexto.md` | Recuperación léxica acotada BM25 (no vectorial), RFCs 1035/9110/8446 | RAM (≤ 0.05 MB) |
| **4. Inferencia Local**| `InferenceEngineAgent`| `respuesta.json` | Ollama / llama.cpp (GGUF Q4_K_M) | Recursos locales |
| **5. Orquestación** | `DiagnosticOrchestratorAgent` | `traza.jsonl` | LangGraph + Tools (dig, curl, openssl) | CPU / Red aislada |
| **6. Interfaz** | `InterfaceCLIAgent` | `diagnostico.json/md` | Typer CLI + FastAPI / HTMX | CPU |
| **7. Evaluación** | `BenchmarkEvaluatorAgent` | `resultados.csv` | psutil, Telemetría rigurosa hardware, SciPy (Kruskal-Wallis, Friedman) | CPU / Telemetría |
| **8. Evaluación Humana**| `HumanValidationAgent`| Artefactos de evaluación | Rúbricas y análisis de concordancia | Evaluación experta |

---

## 2.1. Transparencia Metodológica y Modos de Ejecución

1. **Inferencia Real vs. Simulador Calibrado:**
   - `--live`: Inferencia con el daemon local de Ollama y el modelo seleccionado instalado.
   - `--simulate` (predeterminado): Simulación determinista para verificar el flujo sin ejecutar inferencia real.
2. **Entorno de Red:**
   - `emulado`: Laboratorio interactivo en contenedores Docker Compose (`netdiag-dns-bind9`, `netdiag-http-502`, `netdiag-tls-expired`).
   - `sintetico_determinista`: Escenarios sintéticos calibrados mediante archivos maestros de fallas.
3. **Telemetría de recursos:**
   - La campaña oficial se ejecutó con backend CPU. El equipo utilizó una GPU integrada sin medición de VRAM dedicada; por eso, los resultados reportan RAM del proceso y no presentan esa medición como VRAM.

4. **Arquitectura de Seguridad y Guardrails Defensivos:**
   - **Sandbox Read-Only:** El agente ejecuta diagnósticos no invasivos (`dig`, `curl`, `openssl`) sin permisos de escritura ni alteración del entorno de red.
   - **Protección Anti-SSRF Multicloud:** Bloqueo preventivo de direcciones de metadatos de proveedores cloud (AWS `169.254.169.254`, `fd00:ec2::254`, Alibaba `100.100.100.200`, GCP, Tencent) y Kubernetes CoreDNS.
   - **Cabeceras HTTP de Seguridad (OWASP):** Dashboard Web protegido con CSP estricto, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` y `Permissions-Policy`.
   - **Sanitización de Entradas:** Mitigación de inyección de argumentos en subprocesos (regex en etiquetas Ollama, sanitización de contenedores Docker y normalización de `run_id`).
   - Informe formal de auditoría: [`docs/INFORME_SEGURIDAD.md`](docs/INFORME_SEGURIDAD.md).

## 3. Estructura de Directorios

```
benchapp-ip/
├── configs/                     # Perfiles de hardware, terna de modelos y configuración de benchmark
│   ├── hardware_reference.yaml
│   ├── models.yaml
│   └── benchmark_config.yaml
├── docs/                        # Manuales, guías e informes técnicos
├── scenarios/                   # Capa 1: Catálogo de fallas y topologías de laboratorio
│   ├── catalog/                 # Fichas de escenarios (DNS, HTTP, Gateway, TLS)
│   ├── topologies/              # Archivos clab para BIND9 y Nginx
│   └── injectors/               # Scripts de inyección de anomalías
├── data/                        # Resultados de benchmark, plantillas y datos de ejecución
├── knowledge/                   # Recursos de conocimiento para RAG
│   ├── docs/                    # RFCs y procedimientos
│   └── vectorstore/             # Recursos de recuperación
├── src/                         # Código fuente estructurado por capas
│   ├── core/                    # Contratos Pydantic, configuración y logging
│   ├── layer1_lab/              # Runner de escenarios y topologías
│   ├── layer2_pipeline/         # Parser Drain3 y formateador de ventanas
│   ├── layer3_rag/              # Recuperador léxico acotado BM25 (RAM <= 0.05 MB)
│   ├── layer4_inference/        # Abstracción de modelos y telemetría (TTFT, tok/s, VRAM)
│   ├── layer5_orchestrator/     # Grafo LangGraph y herramientas de lectura de red
│   ├── layer6_interface/        # Typer CLI y panel FastAPI/HTMX
│   ├── layer7_evaluator/        # Arnés experimental, métricas multidimensionales y análisis estadístico
│   └── layer8_human_eval/       # Módulos de evaluación humana
├── tests/                       # Pruebas automatizadas de las capas y flujos
├── pyproject.toml               # Configuración de paquete y dependencias PEP 621
├── requirements.txt             # Dependencias directas para pip
└── README.md
```

---

## 4. Puesta en Marcha y Guía Rápida

### 4.1. Crear y Activar Entorno Virtual
```bash
# Crear entorno virtual con Python 3.11+
python -m venv .venv

# Activar en Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# Activar en Linux/macOS:
# source .venv/bin/activate
```

### 4.2. Instalar el Proyecto y Dependencias
```bash
python -m pip install -e ".[dev]"
```

### 4.3. Ejecutar Pruebas Automatizadas
```bash
python -m pytest -v tests/
```

### 4.4. Comandos de la CLI (`benchapp`)
```bash
# Listar los 18 escenarios L7 del catálogo
benchapp list-scenarios

# Listar la terna de modelos (Qwen3-8B, GLM-4-9B, Phi-4-mini)
benchapp list-models

# Consulta semántica a la base normativa RAG (RFC 1035, 9110, 8446)
benchapp rag-query "cadena de certificados TLS intermedia"

# Ejecutar diagnóstico de un escenario individual
benchapp run-scenario TLS-CHN-01 --model qwen3-8b

# Ejecutar una verificación rápida en modo simulado
benchapp run-benchmark --quick

# Ejecutar la campaña en vivo con Ollama instalado y disponible
benchapp run-benchmark --seeds 42,1337,2026 --repetitions 1 --live

# Diagnóstico integral del entorno (hardware, Ollama y RAG)
benchapp doctor

# Validación de integridad de los 18 escenarios contra contratos Pydantic
benchapp validate-catalog

# Iniciar Dashboard Web interactivo (FastAPI)
benchapp serve-dashboard --port 8000
```

El dashboard está disponible en `http://localhost:8000/`. La vista analítica se encuentra en
`http://localhost:8000/analitica`; los endpoints de exportación están disponibles desde la interfaz.

### 4.5. Despliegue con Docker y Docker Compose
```bash
# Levantar el dashboard interactivo y Ollama con un solo comando:
docker compose up -d

# Acceder al panel web en:
http://localhost:8000
```

---

### 4.6. Resultados de la Campaña de Benchmark

La campaña publicada incluye 162 corridas: 3 modelos × 18 escenarios × 3 semillas (`42`, `1337`, `2026`). Se ejecutó con Ollama en CPU; 27 corridas fueron emuladas en contenedores y 135 usaron escenarios sintéticos deterministas.

| Modelo | Diagnóstico completo | Exactitud estricta de causa raíz | F1 macro (18 clases) | Evidencia automática |
|---|---:|---:|---:|---:|
| **GLM-4-9B-Chat** | 74,1 % (40/54) | **61,1 % (33/54)** | 0,757 | 42,6 % (23/54) |
| **Qwen3-8B** | **87,0 % (47/54)** | 44,4 % (24/54) | **0,848** | 27,8 % (15/54) |
| **Phi-4-mini-instruct** | 64,8 % (35/54) | 25,9 % (14/54) | 0,661 | 0 % (0/54) |
| **Total** | **75,3 % (122/162)** | **43,8 % (71/162)** | — | 23,5 % (38/162) |

Qwen3-8B obtuvo la mayor exactitud de diagnóstico completo; GLM-4-9B-Chat obtuvo la mayor exactitud estricta de causa raíz. Los tiempos de esta campaña corresponden al equipo CPU utilizado y no deben extrapolarse directamente a hardware con aceleración gráfica.

---

## 5. Documentación

- [Guía de operación](docs/GUIA_OPERACION.md)
- [Manual técnico del sistema](docs/MANUAL_TECNICO_SISTEMA.md)
- [Manual de usuario](docs/MANUAL_USUARIO_SISTEMA.md)
- [Informe de seguridad](docs/INFORME_SEGURIDAD.md)
- Código y configuración: `src/`, `configs/` y `pyproject.toml`.
- Catálogo de escenarios y topologías: `scenarios/` e `infra/`.


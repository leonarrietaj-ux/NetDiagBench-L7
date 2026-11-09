# NetDiagBench-L7: Benchmark Reproducible para Diagnóstico de Fallas L7 con SLMs Locales

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Execution: 100% Local](https://img.shields.io/badge/Execution-100%25%20Local-purple.svg)]()
[![Hardware: 8GB VRAM](https://img.shields.io/badge/Hardware-8GB%20VRAM%20|%2032GB%20RAM-orange.svg)]()

> **Proyecto de Grado - Universidad de Pamplona**  
> **Facultad de Ingenierías y Arquitectura - Departamento E.E.S.T.**  
> **Autor:** Juan David León Arrieta (`juan.leon22@unipamplona.edu.co`)  
> **Director:** Mg. Richard Eliseo Mendoza Gáfaro  

---

## 1. Constitución del Proyecto (Restricciones Inquebrantables)

1. **Privacidad y Ejecución 100% Local:** Prohibido el uso de APIs externas (OpenAI, Anthropic, etc.). Ningún dato o traza de red sale a Internet durante las pruebas.
2. **Hardware de Referencia y Cuantización:**
   - GPU dedicada con **8 GB VRAM** (CUDA/ROCm).
   - Memoria del sistema: **32 GB RAM** | CPU: **8 núcleos**.
   - Modelos cuantizados a **4 bits (GGUF Q4_K_M)** ejecutados mediante Ollama / llama.cpp. Sin fine-tuning.
3. **Terna de Modelos de Evaluación:**
   - `Qwen3-8B` (8.2B, Apache 2.0, modo razonamiento conmutable y tool calling nativo).
   - `GLM-4-9B-Chat` (9.0B, GLM-4 License, 81% en Berkeley Function Calling, familia independiente).
   - `Phi-4-mini-instruct` (3.8B, MIT, extremo inferior del eje de parámetros).
4. **Dominio de Fallas L7 sobre IP:** Exclusivamente fallas en servicios DNS (`BIND9`) y HTTP/HTTPS/Web API (`Nginx`/`API Gateway`). Emulación con `containerlab`, datos sintéticos y registros públicos (`Loghub`).
5. **Reproducibilidad Rigurosa:** Temperatura = `0.0`, semillas fijas (`[42, 1337, 2026]`), 3 repeticiones por escenario, registro automático de la huella de hardware.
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

    subgraph L8["Capa 8: Validación Humana (HumanValidationAgent)"]
        HUMAN[Doble Ciego A y B, Dirimente C, Kappa Cohen, ICC 2,1, Alfa Krippendorff] --> HRES[concordancia.json / Evaluaciones v2]
    end

    CSV -->|Muestreo Ciego 54 Casos| L8
```

### Contratos de Intercambio de Artefactos

| Capa | Nombre del Agente | Artefacto Emitido | Herramienta / Estándar | Recurso Clave |
|---|---|---|---|---|
| **1. Laboratorio** | `ScenarioLabAgent` | `escenario.yaml` + Logs | containerlab, BIND9, Nginx, tc netem | CPU / Contenedores |
| **2. Preproceso** | `DataPipelineAgent` | `ventana.jsonl` | Drain3, Fluent Bit, Jinja2 | CPU / RAM |
| **3. RAG** | `RAGKnowledgeAgent` | `contexto.md` | Recuperación léxica acotada BM25 (no vectorial), RFCs 1035/9110/8446 | RAM (≤ 0.05 MB) |
| **4. Inferencia Local**| `InferenceEngineAgent`| `respuesta.json` | Ollama / llama.cpp (GGUF Q4_K_M) | **8 GB VRAM** (GPU) |
| **5. Orquestación** | `DiagnosticOrchestratorAgent` | `traza.jsonl` | LangGraph + Tools (dig, curl, openssl) | CPU / Red aislada |
| **6. Interfaz** | `InterfaceCLIAgent` | `diagnostico.json/md` | Typer CLI + FastAPI / HTMX | CPU |
| **7. Evaluación** | `BenchmarkEvaluatorAgent` | `resultados.csv` | psutil, Telemetría rigurosa hardware, SciPy (Kruskal-Wallis, Friedman) | CPU / Telemetría |
| **8. Validación Humana**| `HumanValidationAgent`| `concordancia.json` | Rúbrica multidimensional (C1-C6, S), Kappa Cohen/Ponderado, ICC(2,1), Krippendorff | Expertos humanos |

---



---

## 2.1. Transparencia Metodológica y Modos de Ejecución

1. **Inferencia Real vs. Simulador Calibrado:**
   - `live_ollama`: Motor de inferencia en vivo conectado al daemon local de Ollama (modelos instalados: `qwen3:8b-q4_K_M`, `glm4:9b-chat-q4_K_M`, `phi4-mini:instruct-q4_K_M`).
   - `deterministic_simulator`: Simulador determinista calibrado para reproducibilidad offline sin GPU dedicada ni dependencias pesadas.
2. **Entorno de Red:**
   - `emulado`: Laboratorio interactivo en contenedores Docker Compose (`netdiag-dns-bind9`, `netdiag-http-502`, `netdiag-tls-expired`).
   - `sintetico_determinista`: Escenarios sintéticos calibrados mediante archivos maestros de fallas.
3. **Telemetría de VRAM:**
   - En plataformas con GPU integrada (e.g. AMD Radeon 610M con memoria compartida del sistema y sin sensor NVML dedicado), el pico físico de VRAM se registra estrictamente como `null` / no disponible, preservando los pesos normativos 40/20/20/20 sin redistribuirlos artificialmente.
4. **Autenticidad de la Evaluación Humana:**
   - Las 108 evaluaciones de los expertos A y B son **evaluaciones humanas reales** preservadas en `data/human_eval/v2/`. La anotación `(obs: simulado)` fue un marcador técnico de plantilla por defecto y no denota evaluación ficticia.

5. **Arquitectura de Seguridad y Guardrails Defensivos:**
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
├── docs/                        # Documentación académica y propuesta de tesis
├── scenarios/                   # Capa 1: Catálogo de fallas y topologías de laboratorio
│   ├── catalog/                 # Fichas de escenarios (DNS, HTTP, Gateway, TLS)
│   ├── topologies/              # Archivos clab para BIND9 y Nginx
│   └── injectors/               # Scripts de inyección de anomalías
├── data/                        # Capa 2: Plantillas Jinja2, Drain3 y configuraciones Fluent Bit
├── knowledge/                   # Capa 3: RFCs, SOPs y catálogo normativo BM25
│   ├── docs/                    # RFC 1035, RFC 9110 y procedimientos
│   └── normativas/              # Corpus normativo indexado (RFC 1035, RFC 9110, RFC 8446)
├── src/                         # Código fuente estructurado por capas
│   ├── core/                    # Contratos Pydantic, configuración y logging
│   ├── layer1_lab/              # Runner de escenarios y topologías
│   ├── layer2_pipeline/         # Parser Drain3 y formateador de ventanas
│   ├── layer3_rag/              # Recuperador léxico acotado BM25 (RAM <= 0.05 MB)
│   ├── layer4_inference/        # Abstracción de modelos y telemetría (TTFT, tok/s, VRAM)
│   ├── layer5_orchestrator/     # Grafo LangGraph y herramientas de lectura de red
│   ├── layer6_interface/        # Typer CLI y panel FastAPI/HTMX
│   ├── layer7_evaluator/        # Arnés experimental, métricas multidimensionales y análisis estadístico
│   └── layer8_human_eval/       # Instrumentos ciegos, correlación auto-vs-humano y concordancia inter-evaluador
├── tests/                       # Pruebas unitarias de contratos y módulos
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

### 4.2. Instalar Dependencias
```bash
pip install -r requirements.txt
pip install -e . --no-deps
```

### 4.3. Ejecutar Pruebas Automatizadas (160 Pruebas Totales / 158 Unitarias)
```bash
.venv\Scripts\pytest.exe -v tests/
# Ejecutar suite de pruebas de seguridad y hardening defensivo
.venv\Scripts\pytest.exe -v tests/test_security_audit.py
```

### 4.4. Comandos de la CLI (`benchapp`)
```bash
# Listar los 18 escenarios L7 del catálogo
.venv\Scripts\benchapp.exe list-scenarios

# Listar la terna de modelos (Qwen3-8B, GLM-4-9B, Phi-4-mini)
.venv\Scripts\benchapp.exe list-models

# Consulta semántica a la base normativa RAG (RFC 1035, 9110, 8446)
.venv\Scripts\benchapp.exe rag-query "cadena de certificados TLS intermedia"

# Ejecutar diagnóstico de un escenario individual
.venv\Scripts\benchapp.exe run-scenario TLS-CHN-01 --model qwen3-8b

# Ejecutar batería de benchmark automatizado (3 modelos x escenarios x 3 semillas)
.venv\Scripts\benchapp.exe run-benchmark --quick
.venv\Scripts\benchapp.exe run-benchmark --seeds 42,1337,2026 --repetitions 1

# Ejecutar análisis correlacional Spearman/Pearson y pruebas de significancia (Tarea 4.1.2)
.venv\Scripts\benchapp.exe analyze-correlation

# Exportar datos y análisis completos a libro Excel (.xlsx) multioja profesional
.venv\Scripts\benchapp.exe export-excel --output data/benchmark_results/benchmark_l7_consolidado.xlsx

# Exportar informes técnicos a PDF con maquetación académica (ReportLab)
.venv\Scripts\benchapp.exe export-pdf --type all           # Informe consolidado unificado
.venv\Scripts\benchapp.exe export-pdf --type comparative   # Informe técnico comparativo OE4
.venv\Scripts\benchapp.exe export-pdf --type correlation   # Análisis correlacional Tarea 4.1.2

# Compilar y exportar el informe técnico consolidado en HTML con gráficos
.venv\Scripts\benchapp.exe export-report --open

# Diagnóstico integral del entorno (hardware, Ollama, VRAM, RAG)
.venv\Scripts\benchapp.exe doctor

# Validación de integridad de los 18 escenarios contra contratos Pydantic
.venv\Scripts\benchapp.exe validate-catalog

# Iniciar Dashboard Web interactivo (FastAPI) para sustentación
.venv\Scripts\benchapp.exe serve-dashboard --port 8000
```

Rutas del Dashboard Web y Endpoints de Exportación:
- `http://localhost:8000/`: Panel interactivo de diagnóstico en vivo, verificación de herramientas y recuperación RAG.
- `http://localhost:8000/analitica`: **Dashboard Analítico Visual** (100% autónomo en SVG) con el Informe Técnico Comparativo (OE4) y el Análisis Correlacional (Tarea 4.1.2).
- `http://localhost:8000/api/export/excel`: Descarga directa del libro **Excel (.xlsx)** con las 10 hojas de datos y análisis.
- `http://localhost:8000/api/export/pdf/consolidated`: Descarga del **Reporte PDF Consolidado** unificado.
- `http://localhost:8000/api/export/pdf/comparative`: Descarga del **Informe Técnico Comparativo OE4 (PDF)**.
- `http://localhost:8000/api/export/pdf/correlation`: Descarga del **Análisis Correlacional (PDF)**.
- `http://localhost:8000/api/report-html`: Informe HTML técnico consolidado.

### 4.5. Despliegue con Docker y Docker Compose
```bash
# Levantar el dashboard interactivo y Ollama con un solo comando:
docker compose up -d

# Acceder al panel web en:
http://localhost:8000
```

---

### 4.6. Resultados Oficiales de la Campaña de Benchmark (162 Corridas)

Campaña experimental oficial con 18 escenarios x 3 modelos x 3 semillas deterministas (`[42, 1337, 2026]`):

| Modelo | Exactitud Estricta (`root_cause`) | Diagnóstico Completo (`full_text`) | Coincidencia de Clase (`fault_class`) | Rúbrica Humana | VRAM Declarada | Puntaje Compuesto |
|---|---:|---:|---:|---:|---:|---:|
| **GLM-4-9B-Chat** | 33 / 54 (61.1%) | 40 / 54 (74.1%) | 40 / 54 (74.1%) | **4.13 / 5.0** | 5.9 GB | 0.8126 |
| **Qwen3-8B** | 24 / 54 (44.4%) | **47 / 54 (87.0%)** | **47 / 54 (87.0%)** | 4.07 / 5.0 | 5.5 GB | **0.8252** |
| **Phi-4-mini-instruct** | 14 / 54 (25.9%) | 35 / 54 (64.8%) | 33 / 54 (61.1%) | 3.55 / 5.0 | **2.8 GB** | 0.7027 |
| **TOTAL / MEDIA** | **71 / 162 (43.8%)** | **122 / 162 (75.3%)** | **120 / 162 (74.1%)** | **3.92 / 5.0** | — | — |

- **Significancia Estadística:** Prueba de Friedman $\chi^2 = 6.8205$, $p = 0.0331$ (significativa a $\alpha=0.05$).
- **Líder Global Multicriterio:** Qwen3-8B (mayor exactitud general y mejor balance eficiencia/memoria).

---

## 5. Documentación y Entregables del Proyecto de Grado

- [E1: Matriz de Caracterización de 12 Modelos y Acta de Selección](docs/E1_matriz_caracterizacion_y_acta_seleccion.md)
- **E2: Código Fuente del Asistente Autónomo Multicapa** (en `src/` y `configs/`)
- **E3: Banco de 18 Escenarios de Falla L7 y Topologías** (en `scenarios/`)
- [E4: Conjunto de Datos y Tabla Comparativa Consolidada](docs/E4_conjunto_datos_y_tabla_comparativa.md)
- [E5: Informe Técnico de Evaluación Comparativa y Selección de Compromiso](docs/E5_informe_tecnico_evaluacion_comparativa_tradeoff.md)
- [E6: Manuscrito de Artículo Académico (Formato IMRyD)](docs/E6_articulo_manuscrito_academico.md)
- [E7: Documento Final de Trabajo de Grado](docs/E7_documento_final_trabajo_de_grado.md)
- [Análisis Correlacional y de Significancia Estadística (Tarea 4.1.2)](data/benchmark_results/analisis_correlacional.md)
- [Guía y Libreto de Presentación para Sustentación de Tesis](docs/PRESENTACION_SUSTENTACION_TESIS.md)
- [Guía de Reproducibilidad para el Jurado Evaluador](docs/GUIA_REPRODUCIBILIDAD.md)
- [Informe Resumen del Benchmark (OE4)](data/benchmark_results/resultados_resumen.md)
- [Dataset Granular del Benchmark (216 corridas en CSV, 27 columnas)](data/benchmark_results/resultados.csv)
- [Informe de Auditoría de Seguridad y Hardening](docs/INFORME_SEGURIDAD.md)
- [Manual Técnico del Sistema](docs/MANUAL_TECNICO_SISTEMA.md)
- [Manual de Usuario y Guía Operativa](docs/MANUAL_USUARIO_SISTEMA.md)
- [Informe Parte 1: Arquitectura y Especificación](docs/INFORME_PARTE_1.md)
- [Informe Parte 2: Implementación y Topologías](docs/INFORME_PARTE_2.md)
- [Informe Parte 3: Ejecución Experimental y Validación](docs/INFORME_PARTE_3.md)
- [Informe Parte 4: Integración, Consolidación y Cierre](docs/INFORME_PARTE_4.md)


# Carpeta D: Guía Integral de Reproducibilidad Experimental (Entregable E3)

Esta guía detalla los pasos de verificación y réplica exacta de las 162 corridas experimentales del benchmark NetDiagBench-L7.

## 1. Requisitos de la Plataforma de Ejecución
- **Sistema Operativo:** Microsoft Windows 11 Pro (64 bits).
- **Python:** Versión 3.11 o superior (entorno virtual `.venv`).
- **RAM Física:** Mínimo 12 GB de memoria RAM disponible.
- **VRAM GPU / Compartida:** Presupuesto operacional de hasta 8.0 GB.
- **Motor de Inferencia:** Ollama v0.5+ para ejecución en vivo o simulador determinista conmutable con cero fuga de datos.

## 2. Parámetros de Reproducibilidad
- **Semillas Pseudoaleatorias Registradas:** `42`, `1337`, `2026`.
- **Matriz de Pruebas:** 3 modelos oficiales × 18 escenarios de red × 3 semillas = **162 corridas**.
- **Temperatura de Inferencia:** `0.0` (modo determinista estricto).
- **Ventana de Contexto Máxima:** 4,096 tokens configurados.
- **Hash de Integridad Normativa:** Evaluador conceptual versionado con resumen SHA-256 (`configs/evaluator_concepts.yaml`).

## 3. Comandos de Verificación de Entorno y Ejecución
```powershell
# Diagnóstico integral del sistema (Capa 6)
benchapp doctor

# Ejecución de la suite completa de 162 corridas
benchapp run-suite --models qwen3-8b,phi-4-mini-instruct,glm-4-9b-chat --seeds 42,1337,2026

# Exportación de resultados consolidados en Excel y PDF
benchapp export-results --format excel
benchapp export-results --format pdf

# Validación de la integridad criptográfica de las trazas emitidas
python -m src.core.trace_validator data/benchmark_results/traza.jsonl
```

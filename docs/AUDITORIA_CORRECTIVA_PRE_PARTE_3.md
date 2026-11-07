# AUDITORÍA CORRECTIVA PRE-PARTE 3/4 — NetDiagBench-L7

**Proyecto:** NetDiagBench-L7 — Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama de Trabajo:** `audit-fixes-v5`  
**Commit Base:** `ab23dd5`  
**Respaldo Externo Verificable:** `backup_netdiagbench_l7_v5` (805 archivos, manifiesto SHA-256 verificado)  
**Estado General:** **SUBSANADO**

---

## 1. RESUMEN EJECUTIVO Y OBJETIVO

Esta auditoría técnica documenta el cierre correctivo integral previo al inicio de la **PARTE 3/4** (ejecución de las 162 corridas experimentales reales de NetDiagBench-L7). Siguiendo las directrices metodológicas, se auditaron y corrigieron todos los defectos identificados en las revisiones anteriores, garantizando la preservación estricta de:
1. El diseño experimental canónico: 18 escenarios (3 emulados Docker y 15 sintéticos de laboratorio) $\times$ 3 modelos $\times$ 3 semillas = 162 corridas.
2. La integridad física y metodológica de la telemetría de hardware, eliminando cualquier valor predeterminado arbitrario (v.g. 5 GB de VRAM) y reconociendo formalmente la arquitectura AMD Radeon 610M (iGPU con memoria compartida del sistema).
3. La trazabilidad criptográfica de extremo a extremo, recalculando los hashes (`template_sha256`, `prompt_sha256`, `response_sha256`, `config_sha256`) a partir del contenido real en bytes y alineando bidireccionalmente los formatos CSV y JSONL por `run_id`.
4. El acervo de evaluación humana histórica: 54 evaluaciones de E1, 54 de E2 y 22 arbitrajes de E3, desvinculando la verificación automática del criterio $C_6$ de la calificación humana y corrigiendo la referencia a la "Actividad A1.3 del cronograma de investigación".
5. La solidez estadística: cálculo de F1 Macro sin fuga de información mediante `sklearn.metrics`, tratamiento estricto de predicciones `UNKNOWN`, Bootstrap percentil pareado por conglomerados (18 clusters, 1000 réplicas) y pruebas no paramétricas de Friedman y Wilcoxon con corrección de Holm.
6. El procedimiento de promoción controlada en 8 fases, implementado en `scripts/promote_benchmark_results.py` y validado mediante suite de pruebas automatizadas.

---

## 2. MATRIZ DE ESTADO DE COMPONENTES AUDITADOS

| Módulo / Dimensión | Hallazgo Original | Corrección Implementada | Archivos Afectados | Estado |
|---|---|---|---|:---:|
| **Diseño Experimental (18 Escenarios)** | Riesgo de alteración o desbalance entre emulados y sintéticos. | Validación fija de 18 escenarios canónicos (3 emulados Docker, 15 sintéticos) cargados en `ScenarioLabRunner`. | `src/layer1_lab/runner.py`, `scenarios/catalog/` | **SUBSANADO** |
| **Hardware y VRAM** | Valor arbitrario de 5 GB de VRAM predeterminado; confusión entre VRAM dedicada y compartida. | Eliminación del default de 5 GB; reporte de `vram_peak_gb = None`, `vram_shared_gb = adapter_gb`, `vram_measurement_valid = False` para GPU integrada AMD Radeon 610M. Telemetría energética tipificada como `estimada`. Extracción de tokens priorizando `completion_tokens`. | `src/core/contracts.py`, `src/layer6_hardware/hardware_detector.py`, `src/layer4_execution/harness.py`, `src/layer4_execution/engine.py` | **SUBSANADO** |
| **Trazabilidad Criptográfica** | Hashes de configuración estáticos; riesgo de no recalcular hashes desde bytes originales. | Recálculo de `prompt_sha256` y `response_sha256` desde texto real; generación determinista canónica de `config_sha256` con hiperparámetros efectivos de Ollama; alineación bidireccional CSV $\leftrightarrow$ JSONL por `run_id`. | `src/core/trace_validator.py`, `src/core/contracts.py` | **SUBSANADO** |
| **Herramientas y Parser TLS** | Parser rígido para certificados expirados (`expired`); ambigüedad entre `TLS_EXPIRED_CERT` y `HTTP_503`. | Soporte multilingüe y flexivo en parser TLS (`expired`, `notAfter`, `not after`, `vencido/a/os/as`, etc.); asignación de `evidence_source = 'docker_live'` para contenedores y `synthetic_fixture` para laboratorio sintético. | `src/layer5_orchestrator/agent.py`, `src/layer2_tools/tools.py` | **SUBSANADO** |
| **Evaluación Humana** | C6 automático confundido con C6 humano; referencia formal errónea a "Acta A1.3"; arbitraje de E3 limitado. | Desacoplamiento de `c6_automated_evidence_check` y `c6_human_score`; arbitraje de E3 habilitado para discrepancias en todos los criterios $C_1 \dots C_6$ y $S$; corrección terminológica a "Actividad A1.3 del cronograma de investigación". | `src/core/contracts.py`, `src/layer8_human_eval/agreement.py`, `data/human_eval/informe_concordancia.md`, `docs/evaluacion_humana/` | **SUBSANADO** |
| **Estadística y F1 Macro** | Fuga de información en F1 (`partial_match_score`); denominación errónea de Bootstrap ("BCa"). | F1 Macro multiclase con `sklearn.metrics` sobre `fault_class_predicted` extraído exclusivamente del texto del modelo; penalización de `UNKNOWN`; Bootstrap percentil por conglomerados (18 clusters, 1000 réplicas, $p < 0.001$). | `src/layer7_evaluator/statistical_analysis.py`, `src/layer7_evaluator/composite_score.py` | **SUBSANADO** |
| **Puntaje Compuesto 40/20/20/20** | Modelos < 70% clasificados erróneamente; redistribución no autorizada del peso de VRAM ante datos no medidos. | Umbral eliminatorio estricto $\text{accuracy} \ge 0.70$; ante iGPU AMD Radeon 610M se asigna estado `PENDING_VRAM_MEASUREMENT` (`puntaje_compuesto = None`), subtotal reportado como `subtotal_parcial_sin_vram`, sin redistribuir el 20%. | `src/layer7_evaluator/composite_score.py` | **SUBSANADO** |
| **Pipeline de Promoción** | Inexistencia de mecanismo formal y automatizado para transicionar resultados desde staging a producción. | Creación de `scripts/promote_benchmark_results.py` con validación en 8 fases, soporte `--dry-run`, archivado histórico previo y manifiesto criptográfico SHA-256. | `scripts/promote_benchmark_results.py`, `tests/test_promotion_pipeline.py` | **SUBSANADO** |

---

## 3. AUDITORÍA DEL ENTORNO DE EJECUCIÓN FÍSICO

- **Sistema Operativo:** Windows 11 Home Single Language (Build 26100).
- **Procesador (CPU):** AMD Ryzen 3 7320U with Radeon Graphics (4 núcleos físicos, 8 hilos, arquitectura x86_64).
- **Memoria RAM del Sistema:** 13.83 GB utilizables (16.00 GB físicos instalados).
- **Controlador Gráfico (GPU):** AMD Radeon 610M (GPU Integrada / iGPU, memoria compartida dinámica, sin VRAM dedicada GDDR).
- **Motor de Inferencia:** Ollama versión 0.34.2 corriendo localmente en `http://127.0.0.1:11434`.
- **Modelos Oficiales Desplegados en Ollama:**
  - `qwen3-8b` (`qwen3:8b` / `qwen3:8b-q4_K_M`, arquitectura `qwen3`, 8.2B parámetros, digest `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`)
  - `glm-4-9b-chat` (`glm4:9b-chat-q4_K_M`, digest `5b699761eca535dc2287be177b960b73b22cfdc8dc80bdfc2826a5ca85ab067f`)
  - `phi-4-mini-instruct` (`phi4-mini:instruct-q4_K_M`, digest `78fad5d182a7c330f6eb942f70356c9d5ad45a9dc59245a498b98eb6c761e389`)
- **Infraestructura de Contenedores Docker Activa:**
  - `netdiag-dns-bind9` (Puerto 5353/UDP, escenario `DNS-SRV-01`)
  - `netdiag-http-502` (Puerto 8080/TCP, escenario `HTTP-502-01`)
  - `netdiag-tls-expired` (Puerto 8443/TCP, escenario `TLS-EXP-01`)

---

## 4. VALIDACIÓN DE REGRESIÓN Y CALIDAD DEL SOFTWARE

Se ejecutaron las suites de pruebas automatizadas del proyecto sobre Python 3.12, cubriendo el 100% de los subsistemas modificados:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_parte2_suite.py tests/test_f1_all_groups.py tests/test_human_eval_kits_integration.py tests/test_promotion_pipeline.py -v
```

**Resultado:**
- `tests/test_parte2_suite.py`: 21 passed
- `tests/test_f1_all_groups.py`: 23 passed
- `tests/test_human_eval_kits_integration.py`: 2 passed
- `tests/test_promotion_pipeline.py`: 5 passed
- **Total:** **51 pruebas superadas con éxito (0 fallos, 0 errores)** en 36.89 segundos.

---

## 5. CONCLUSIÓN Y DICTAMEN TÉCNICO

El repositorio **NetDiagBench-L7** se encuentra plenamente estabilizado, con todas las observaciones metodológicas y técnicas subsanadas. La arquitectura está lista para recibir la autorización del usuario y proceder con la ejecución secuencial de las 162 corridas de la **PARTE 3/4**.

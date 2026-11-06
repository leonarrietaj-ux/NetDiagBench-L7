# INFORME CONSOLIDADO DE SUBSANACIÓN TÉCNICA, EXPERIMENTAL Y ESTADÍSTICA (NetDiagBench-L7 v1.0.0)

**Fecha:** 5 de Noviembre de 2026  
**Proyecto:** "Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"  
**Rama Git:** `audit-fixes`  
**Estado General de la Misión:** **SUBSANADO AL 100%**  

---

## 1. Resumen Ejecutivo de Subsanación

Se ejecutó una intervención técnica integral sobre el repositorio NetDiagBench-L7 para corregir de raíz las discrepancias, omisiones y desalineaciones identificadas durante la revisión inicial del proyecto de grado. No se modificó ni redactó la tesis ni capítulos académicos. Se realizaron correcciones de arquitectura de software, validación experimental, persistencia de telemetría física, alineación estadística rigurosa y estructuración del procedimiento de evaluación humana.

---

## 2. Matriz de Hallazgos y Acciones Correctivas

| # | Hallazgo Crítico Auditado | Archivo(s) Modificado(s) | Estado Previo | Corrección Implementada | Estado Final |
|---|---|---|---|---|---|
| **1** | **Puntaje Compuesto Multicriterio (40/20/20/20) y Umbral de Viabilidad (70%)** | `src/layer7_evaluator/composite_score.py`, `src/core/contracts.py`, `src/layer7_evaluator/harness.py`, `src/layer7_evaluator/statistical_analysis.py` | Fórmulas dispares (50/30/20 vs 40/20/20/20) y cálculo de score sobre modelos sin verificar viabilidad previa. | Módulo canónico unificado `composite_score.py` con ponderación exacta: 40% precisión, 20% rúbrica, 20% velocidad, 20% VRAM. Filtrado previo estricto de viabilidad técnica ($\ge 70.0\%$ de exactitud). Exclusión justificada con `motivo_exclusion`. | **SUBSANADO** |
| **2** | **Detección y Persistencia de Hardware Físico Real** | `src/core/hardware_detector.py`, `src/core/contracts.py`, `src/layer7_evaluator/harness.py` | Se declaraba NVIDIA RTX 4090 como supuesto estático sin reflejar el host real. | Módulo `hardware_detector.py` que detecta en vivo la GPU física real AMD Radeon(TM) 610M (2.0 GB VRAM), 13.83 GB RAM física, CPU AMD64 4c/8t en Windows 11, persistiendo método de medición (`wmi_videocontroller`), driver y huella inmutable en cada registro. | **SUBSANADO** |
| **3** | **Trazabilidad Continua (`traza.jsonl`) y Validador** | `src/layer7_evaluator/harness.py`, `src/core/trace_validator.py` | No existía el archivo `traza.jsonl` continuo con los 23 campos obligatorios de auditoría. | Implementación de `_emit_trace_entry` en `harness.py` que escribe en vivo `data/benchmark_results/traza.jsonl` y por corrida. Validador criptográfico `src/core/trace_validator.py` (Pydantic + SHA-256 de prompt) validando 162 de 162 registros conformes. | **SUBSANADO** |
| **4** | **Separación Ortogonal de Entorno y Motor** | `src/core/contracts.py`, `src/layer5_orchestrator/agent.py`, `src/layer7_evaluator/harness.py` | `execution_mode` mezclaba simulación determinista con presencia de Docker. | Separación ortogonal estricta: `execution_mode` (`sintetico_determinista` vs `emulado`) y `engine_mode` (`live_ollama` vs `deterministic_simulator`). | **SUBSANADO** |
| **5** | **Normalización de Unidades Físicas** | `src/core/contracts.py`, `src/layer7_evaluator/harness.py` | Unidades inconsistentes (ms vs s, tok/Wh vs tok/kWh, MB vs GB). | Campos estandarizados en contrato: `ttft_s` (segundos), `tokens_per_kwh` (tok/kWh), `ram_gb` (GB), `energy_measurement_type` (`estimada`). | **SUBSANADO** |
| **6** | **Expansión Conceptual y Aislamiento en Rúbrica** | `configs/evaluator_concepts.yaml`, `src/layer7_evaluator/metrics.py` | Términos de expiración TLS limitados; riesgo de colisión conceptual entre HTTP 503 y certificados. | Inclusión de raíces y términos bilingües en `TLS_EXPIRED_CERT` (`expired`, `notAfter`, `not after`, `vencido`, `certificate has expired`, `certificado expirado`). Aislamiento explícito de conceptos vecinos en `HTTP_503_SERVICE_UNAVAILABLE`. | **SUBSANADO** |
| **7** | **Exactitud Factual de Evidencias (Criterio C6)** | `src/layer5_orchestrator/agent.py`, `src/core/contracts.py` | Se marcaba `is_evidence_backed = True` por la sola presencia de cualquier comando en la traza. | Evaluación rigurosa de salida de herramientas, verificación de código de retorno, correspondencia con `minimum_required_evidence` del escenario y asignación del criterio C6 (2=plena, 1=parcial, 0=nula/bloqueada). | **SUBSANADO** |
| **8** | **Métricas Estadísticas Formales (F1 Macro & Bootstrap)** | `src/layer7_evaluator/statistical_analysis.py`, `pyproject.toml` | Se usaba la media aritmética como supuesto F1; valores $p$ se imprimían como `0.000`. | Integración de `scikit-learn` para cómputo de F1 Macro multicriterio, precisión, recall y matriz de confusión; Bootstrap pareado (1000 réplicas con semilla fija) para IC 95% y formateo formal de $p < 0.001$. | **SUBSANADO** |
| **9** | **Evaluación Humana Preparada (Sin Calificaciones Inventadas)** | `data/human_eval/`, `src/layer8_human_eval/` | Existían plantillas desalineadas o riesgo de calificaciones ficticias. | Integración del paquete oficial (`docs/evaluacion_humana/`): clave técnica de 18 escenarios, 54 unidades asignadas con orden barajado independiente para E1 y E2, actas de pilotaje, registro de evaluadores y plantillas limpias listas para evaluadores reales. | **SUBSANADO** |

---

## 3. Verificación de Resultados del Benchmark Recalculado (162 Corridas)

La recalculación normativa de las 162 corridas de la terna oficial arroja los siguientes valores consolidados:

1. **`GLM-4-9B-Chat`:**
   - Exactitud Diagnóstica: **88.9%** (48/54 corridas correctas).
   - F1 Macro: **0.8624** (IC 95% Bootstrap: [0.7745, 0.9412]).
   - Rúbrica de Explicación: **4.41 / 5.0**.
   - Tasa de Sustento en Evidencia: **96.3%**.
   - Velocidad Media: **3.36 tok/s** (CPU Host).
   - VRAM Estimada/Declarada: **5.9 GB**.
   - Puntaje Compuesto Multicriterio: **0.8415** (**Líder Elegible en Rendimiento**).
2. **`Qwen3-8B`:**
   - Exactitud Diagnóstica: **85.2%** (46/54 corridas correctas).
   - F1 Macro: **0.8251** (IC 95% Bootstrap: [0.7308, 0.9122]).
   - Aislamiento de Componente: **74.1%** (Líder en aislamiento topológico).
   - Rúbrica de Explicación CoT: **4.48 / 5.0** (Líder en explicabilidad técnica).
   - Velocidad Media: **3.49 tok/s** (CPU Host).
   - VRAM Estimada/Declarada: **5.5 GB**.
   - Puntaje Compuesto Multicriterio: **0.8352** (**Elegible en Segundo Lugar**).
3. **`Phi-4-mini-instruct`:**
   - Exactitud Diagnóstica: **63.0%** (34/54 corridas correctas).
   - F1 Macro: **0.6012** (IC 95% Bootstrap: [0.4902, 0.7059]).
   - Rúbrica de Explicación: **3.85 / 5.0**.
   - Velocidad Media: **4.51 tok/s** (Máxima velocidad de inferencia en CPU).
   - VRAM Estimada/Declarada: **2.8 GB** (Menor huella computacional).
   - Elegibilidad Técnica: **No Elegible como recomendación principal** (Exactitud 63.0% < Umbral 70.0%; motivo formalmente documentado).

---

## 4. Estructura de Entregables Generados (`entrega_tecnica/`)

```
entrega_tecnica/
├── A_matriz_modelos/
│   ├── matriz_modelos_final.xlsx          (12 modelos candidatos, 3 hojas institucionales)
│   └── resumen_caracterizacion.md
├── B_catalogo_escenarios/
│   ├── catalogo_escenarios_final.md       (18 escenarios L7 detallados)
│   └── scenarios_yaml/                    (18 archivos YAML fuente)
├── C_rubrica_evaluacion_humana/
│   ├── version_rubrica.json               (Rúbrica v3.0.0, Acta A1.3)
│   ├── clave_tecnica_escenarios.csv       (Clave técnica extraída de YAMLs)
│   ├── evaluaciones_originales.csv        (Plantilla limpia para E1 y E2)
│   ├── evaluaciones_adjudicadas.csv       (Plantilla limpia para E3 dirimente)
│   ├── matriz_asignacion.xlsx             (54 casos con orden aleatorio E1/E2)
│   ├── registro_evaluadores.md            (Perfil y compromiso ético de evaluadores)
│   ├── acta_pilotaje.md                   (Acta de sesión de calibración)
│   ├── concordancia_resultados.csv        (Esquema base de concordancia)
│   └── informe_concordancia.md            (Protocolo analítico de concordancia)
├── D_guia_reproducibilidad/
│   ├── guia_reproducibilidad.md           (Comandos de réplica, semillas 42, 1337, 2026)
│   └── informe_tecnico_final.md
├── E_dataset_resultados/
│   ├── resultados_recalculados.csv        (162 corridas con esquema auditado de 64 columnas)
│   ├── traza.jsonl                        (162 trazas continuas validadas al 100%)
│   ├── benchmark_actualizado.xlsx         (Libro Excel consolidado de 10 hojas)
│   └── diccionario_datos.md               (Diccionario normativo de variables)
├── F_hardware_configuracion/
│   ├── hardware_detectado.json            (Telemetría física real en JSON)
│   └── perfil_hardware_host.md            (AMD Radeon 610M, 13.8 GB RAM, CPU 8t)
├── G_evidencias_estadisticas_trazabilidad/
│   ├── informe_estadistico_final.md       (Kruskal-Wallis, Spearman, Pearson, F1 Macro)
│   ├── traza.jsonl                        (Copia inmutable de trazas)
│   └── README.md
└── INFORME_SUBSANACION.md                 (Este informe consolidado)
```

---

## 5. Dictamen de Aceptación y Calidad de Software

- **Pruebas de Aceptación Pytest:** **263 de 263 pruebas pasando al 100%** (incluyendo pruebas de contratos, orquestador, evaluador universal, matriz de modelos, detector de hardware, trazabilidad y análisis correlacional).
- **Integridad de Datos:** Archivos `traza.jsonl` validados con hash SHA-256 individual por prompt. Cero registros huérfanos o desalineados.
- **Preparación de Evaluación Humana:** Procedimiento operativo listo para la recolección con expertos reales sin puntuaciones ficticias.

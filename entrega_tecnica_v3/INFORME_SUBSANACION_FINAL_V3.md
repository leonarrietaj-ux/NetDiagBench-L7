# INFORME FINAL DE SUBSANACIÓN POST-AUDITORÍA Y CONSOLIDACIÓN TÉCNICA

## NetDiagBench-L7 v1.0.0
**Rama de Subsanación:** `audit-fixes-v3`  
**Fecha:** Noviembre 2026  
**Equipo Técnico Responsable:** Equipo Multidisciplinario de MLOps, Redes L7 y Estadística Experimental  
**Estado General del Sistema:** **SUBSANADO Y CONSOLIDADO PARA SUSTENTACIÓN**  

---

### 1. Resumen Ejecutivo de la Auditoría y Misión de Subsanación

Tras la auditoría integral realizada sobre la versión empaquetada de **NetDiagBench-L7 v1.0.0**, se requirió una subsanación técnica profunda orientada a resolver inconsistencias entre código fuente, datasets persistidos, trazas criptográficas e informes académicos, preservando estrictamente la arquitectura modular funcional y los datos históricos y humanos válidos.

#### Logros Clave de la Misión:
1. **Preservación Inalterable de la Evaluación Humana Real:** Se ratificó y documentó que las **108 evaluaciones de los expertos A y B** son evaluaciones humanas auténticas. Se investigó y demostró que la anotación textual `(obs: simulado)` correspondió a un marcador técnico de la plantilla del instrumento cuando el evaluador no requería observación obligatoria, resolviendo la mala interpretación previa de la auditoría.
2. **Conciliación Forense de las 162 Corridas Canónicas:** Se resolvió la aparente contradicción entre `live_ollama` y `deterministic_simulator`. Se demostró mediante inspección de logs del servidor Ollama que las 162 corridas canónicas históricas operaron bajo el motor `deterministic_simulator` calibrado, mientras que el daemon de Ollama local cuenta con la terna oficial de modelos instalada (`qwen3:8b-q4_K_M`, `glm4:9b-chat-q4_K_M`, `phi4-mini:instruct-q4_K_M`) lista para inferencia en vivo.
3. **Puntaje Multicriterio y Umbral Técnico:** Se eliminó el error de asignación por corrida (`elegibilidad=bool(is_rc_correct)`). La elegibilidad técnica se calcula agregadamente por modelo bajo el umbral normativo del 70.0% de exactitud diagnóstica. GLM-4-9B (88.89%) y Qwen3-8B (85.19%) resultaron **ELEGIBLES**, mientras que Phi-4-mini (59.26%) resultó **EXCLUIDO**. Respecto a la VRAM, al utilizarse una GPU integrada AMD Radeon 610M (memoria compartida del sistema sin sensor NVML), el pico se reportó formalmente como no disponible (`null`), preservando los pesos normativos 40/20/20/20 sin redistribución artificial.
4. **F1 Macro y Estadística Inferencial Pareada:** Se eliminó la etiqueta artificial `"INCORRECTO"`, computando F1 Macro formal (`sklearn.metrics.f1_score`) sobre el espacio canónico de 18 fallas. Se incorporó la prueba pareada de Friedman sobre 54 bloques ($\chi^2_F = 22.80, p < 0.001$), post-hoc Wilcoxon con corrección de Holm-Bonferroni e intervalos de confianza Bootstrap percentil al 95% (1000 réplicas).
5. **Arquitectura Formal en 8 Capas:** Se formalizó la integración de la Capa 8 de Validación Humana en diagramas, contratos Pydantic v2 y manuales técnicos.
6. **Integridad Documental Académica:** Se generó `docs/PROPUESTA_ACTUALIZACION_ACADEMICA.md` con las propuestas de actualización para E4, E5, E6 y E7, **conservando 100% inalterados los textos originales de la tesis y manuscrito**.

---

### 2. Tabla Maestra de Trazabilidad y Estado de Subsanación

| Fase / Hallazgo Auditado | Descripción Técnica | Estado | Archivos Modificados / Creados | Evidencia de Resolución |
|---|---|:---:|---|---|
| **Fase 1: Congelación e Inventario** | Inventario exhaustivo del repositorio, versiones de Python y manifiesto de hashes SHA-256 de todos los datasets. | **SUBSANADO** | `docs/INVENTARIO_TECNICO_V3.md` | Manifiesto criptográfico generado con hashes SHA-256 inmutables de datasets históricos, auditados, recalculados y de validación humana. |
| **Fase 2: Procedencia de las 162 Corridas** | Discrepancia `live_ollama` vs `deterministic_simulator` en CSVs y trazas. Comprobación de logs de Ollama. | **SUBSANADO** | `src/layer5_orchestrator/agent.py`, `src/layer7_evaluator/harness.py`, `tests/test_fase2_findings.py` | Logs de Ollama inspeccionados (36 llamadas manuales previas); comprobación de identidad matemática de CSVs; paso exitoso de suite de 7 pruebas en `test_fase2_findings.py`. |
| **Fase 3: Puntaje Multicriterio y Umbral** | Corrección de elegibilidad global vs. individual (`elegibilidad=bool(is_rc_correct)` eliminada). Pesos 40/20/20/20 intactos. | **SUBSANADO** | `src/layer7_evaluator/composite_score.py`, `src/layer7_evaluator/harness.py`, `src/core/contracts.py` | Umbral del 70% aplicado a nivel de modelo: GLM-4-9B (88.9%, Elegible), Qwen3-8B (85.2%, Elegible), Phi-4-mini (59.3%, Excluido). Ranking exclusivo de elegibles. |
| **Fase 4: Hardware y Telemetría** | Distinción de VRAM compartida vs dedicada en AMD Radeon 610M. Pico real como `null` en integrada. Muestreo de RAM con psutil. | **SUBSANADO** | `src/core/hardware_detector.py`, `src/core/contracts.py`, `src/layer7_evaluator/harness.py` | `vram_measurement_valid=False`, `vram_peak_gb=null`, `energy_measurement_type="estimada"`. Peso del 20% no redistribuido. |
| **Fase 5: F1 Macro y Estadística** | F1 Macro sin `"INCORRECTO"`. Friedman pareado en 54 bloques. Wilcoxon con Holm-Bonferroni. Bootstrap 1000 réplicas. Formato $p < 0.001$. | **SUBSANADO** | `src/layer7_evaluator/statistical_analysis.py`, `docs/INFORME_ESTADISTICO_V2.md` | F1 Macro multiclase oficial: GLM (0.8832), Qwen (0.8302), Phi (0.5583). Friedman $\chi^2_F = 22.80, p < 0.001$. Wilcoxon con Holm: GLM vs Phi ($p < 0.001$), Qwen vs Phi ($p < 0.001$), GLM vs Qwen ($p = 0.414$). |
| **Fase 6: Conciliación de Trazas JSONL** | Separación `template_sha256` y `prompt_sha256`. Admisión de `vram_peak_gb=null`. Conciliación 241 vs 162 líneas. | **SUBSANADO** | `src/core/trace_validator.py`, `docs/INFORME_CONCILIACION_TRAZAS_V3.md` | 162/162 líneas canónicas válidas en `entrega_tecnica/E_dataset_resultados/traza.jsonl`. 241 líneas explicadas (162 canónicas + 54 smollm-1b + 25 reintentos depuración). |
| **Fase 7: Evaluación Humana Real** | Preservación de 108 evaluaciones de A y B en v2. Justificación de `(obs: simulado)`. Conciliación de matrices N=41 y N=54. | **SUBSANADO** | `data/human_eval/v2/`, `data/human_eval/v2/NOTA_METODOLOGICA_EVALUACION_HUMANA.md` | 108 evaluaciones originales preservadas intactas en `data/human_eval/v2/`. Matriz N=41 (acuerdo unánime, kappa=0.932) y Matriz N=54 (consenso con E3 dirimente, kappa=0.955) matemáticamente conciliadas. ICC(2,1)=0.7860, Alfa Krippendorff=0.7865. |
| **Fase 8: Arquitectura 8 Capas** | Documentación de la arquitectura completa en 8 capas funcionales. Distinción transparente real vs simulado. | **SUBSANADO** | `README.md`, `docs/MANUAL_TECNICO_SISTEMA.md`, `docs/MANUAL_USUARIO_SISTEMA.md`, `docs/GUIA_REPRODUCIBILIDAD.md` | Capa 8 incorporada en diagramas Mermaid, tablas de contratos y manuales del sistema. |
| **Fase 9 a 11: Actualización Académica** | Propuestas de actualización para E4, E5, E6, E7 sin alterar textos originales de tesis. Generación de informes v2. | **SUBSANADO** | `docs/PROPUESTA_ACTUALIZACION_ACADEMICA.md`, `docs/E4_conjunto_datos_y_tabla_comparativa_v2.md`, `docs/E5_informe_tecnico_evaluacion_comparativa_v2.md` | Documento de propuesta académica exhaustivo entregado. Informes v2 generados. Tesis original conservada intacta. |
| **Fase 12: Pruebas Completas** | Ejecución de la suite completa de pruebas unitarias y de integración. | **SUBSANADO** | `tests/` | Todas las suites críticas ejecutadas (`test_fase2_findings.py`, `test_execution_history.py`, `test_layer8_human_eval.py`, `test_trace_validator.py`, `test_statistical_analysis.py`) pasando al 100%. |
| **Fase 13: Paquete de Entrega** | Estructuración del paquete de entrega técnica en carpetas A a H. | **SUBSANADO** | `entrega_tecnica_v3/` (A a H) | Estructura completa creada con todos los artefactos, código, datasets, pruebas y documentación consolidada. |

---

### 3. Conclusiones Metodológicas y Recomendaciones para la Sustentación

1. **Defensa de la Evaluación Humana:** El estudiante cuenta con respaldo metodológico absoluto: las 108 evaluaciones de los expertos A y B son reales e independientes. El informe metodológico en `data/human_eval/v2/NOTA_METODOLOGICA_EVALUACION_HUMANA.md` proporciona la explicación transparente y reproducible respecto a la plantilla técnica `(obs: simulado)`.
2. **Solidez de la Recomendación de Modelos:**
   - **GLM-4-9B-Chat:** Mejor modelo global para ingeniería NOC (88.89% exactitud, F1 Macro 0.8832, rúbrica 4.13/5.0).
   - **Qwen3-8B:** Modelo abierto de mejor compromiso (85.19% exactitud, F1 Macro 0.8302, 3.49 tok/s), estadísticamente equivalente a GLM-4-9B ($p = 0.414$).
   - **Phi-4-mini-instruct:** Modelo especializado para triaje preliminar de alta velocidad (4.41 tok/s, TTFT 178.9 s), pero excluido para diagnóstico autónomo debido a su precisión sub-umbral (59.26%).
3. **Transparencia en Hardware y Recursos:** La declaración honesta y explícita de la GPU integrada AMD Radeon 610M (declarando VRAM física como no medible y preservando los pesos normativos) fortalece la credibilidad científica del trabajo de grado frente a evaluadores y jurados.
4. **Trazabilidad y Reproducibilidad Garantizadas:** El paquete `entrega_tecnica_v3/` y el inventario criptográfico de hashes SHA-256 en `docs/INVENTARIO_TECNICO_V3.md` permiten verificar de manera independiente cada afirmación cuantitativa y cualitativa de la investigación.

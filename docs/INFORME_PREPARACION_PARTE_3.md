# INFORME DE PREPARACIÓN Y CIERRE PREVIO A LA PARTE 3/4 DE NetDiagBench-L7

**Proyecto:** NetDiagBench-L7 — Benchmarking de Modelos de Lenguaje para Diagnóstico L7  
**Institución:** Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama Activa:** `audit-fixes-v5`  
**Commit de Cierre:** `ab23dd5`  
**Respaldo Externo Verificable:** `C:\Users\USUARIO\OneDrive\Escritorio\backup_netdiagbench_l7_v5`  
**Estado General:** **SUBSANADO Y LISTO PARA AUTORIZACIÓN**

---

## 1. OBJETIVO DEL INFORME

El presente documento constituye el dictamen final de preparación técnica y metodológica previo al inicio de la **PARTE 3/4** de NetDiagBench-L7. Certifica que todos los defectos identificados en las auditorías de las Partes 1 y 2 han sido rigurosamente corregidos, verificados y cubiertos por pruebas unitarias e integrales, dejando la arquitectura en un estado óptimo para la ejecución controlada de las 162 corridas experimentales definitivas.

---

## 2. RESUMEN DE SUBSANACIONES TÉCNICAS REALIZADAS

### 2.1. Conservación Estricta del Diseño Experimental (Sección 3)
- Se consolidó la estructura de los 18 escenarios de red:
  - **3 Escenarios Emulados en Docker:** `TLS-EXP-01` (puerto 8443), `HTTP-502-01` (puerto 8080), `DNS-SRV-01` (puerto 5353) $\rightarrow$ 27 corridas.
  - **15 Escenarios Sintéticos de Laboratorio:** `DNS-DEL-01`, `DNS-NXD-01`, `DNS-REF-01`, `DNS-TRUNC-01`, `HTTP-403-01`, `HTTP-429-01`, `HTTP-500-01`, `HTTP-503-01`, `HTTP-504-01`, `HTTP-ORIGIN-01`, `HTTP-POOL-01`, `NET-LAT-01`, `TLS-CHN-01`, `TLS-CIPH-01`, `TLS-SNI-01` $\rightarrow$ 135 corridas.
  - **Total Corridas Canónicas:** 162 corridas ($18 \text{ escenarios} \times 3 \text{ modelos} \times 3 \text{ semillas}$).
- **Estado:** **SUBSANADO**

### 2.2. Hardware, VRAM y Telemetría Rigurosa (Sección 4)
- **Cero Valores Arbitrarios:** Se eliminó cualquier valor predeterminado de 5 GB de VRAM.
- **Detección Fiel de Hardware:** Se preservó la detección real del procesador AMD Ryzen 3 7320U (13.83 GB RAM utilizables) y del adaptador gráfico AMD Radeon 610M (iGPU).
- **Tratamiento de Memoria Compartida:** Dado que el hardware no posee VRAM dedicada física, el sistema registra `vram_peak_gb = None`, `vram_declared_gb = None`, `vram_shared_gb = adapter_gb`, `vram_measurement_valid = False`, `vram_measurement_method = "integrated_gpu_shared_unmeasured"` y `vram_measurement_status = "shared_only"`.
- **Extracción de Tokens y Energía:** Se extraen tokens generados priorizando `completion_tokens` y la telemetría energética se clasifica expresamente como `"estimada"`.
- **Estado:** **SUBSANADO**

### 2.3. Trazabilidad Criptográfica y Configuración Canónica (Sección 5)
- **Recálculo desde Bytes Fuente:** El módulo `src/core/trace_validator.py` valida que `prompt_sha256` y `response_sha256` correspondan al hash SHA-256 exacto recalculado sobre los textos fuente.
- **Canonical Config:** Se implementó `compute_canonical_config_sha256` capturando deterministamente los hiperparámetros efectivos enviados a Ollama (`model`, `digest`, `temperature`, `top_p`, `seed`, `num_ctx`, `num_predict`, `repeat_penalty`, `backend`, `timeout`).
- **Alineación Bidireccional:** Todo registro de resultados tabulares (`resultados.csv`) coincide de forma inyectiva y sobreyectiva con el registro JSONL (`traza.jsonl`) a través del identificador único `run_id`.
- **Estado:** **SUBSANADO**

### 2.4. Salidas de Herramientas y Parser TLS Multilingüe (Sección 6)
- **Aislamiento Criptográfico vs Web:** Se garantizó que los diagnósticos de `TLS_EXPIRED_CERT` no se confundan con códigos HTTP de backend (`HTTP_503` o `HTTP_500`).
- **Parser TLS Flexivo:** Reconoce variantes en inglés y español, tanto en singular como en plural (`expired`, `notAfter`, `vencido/a/os/as`, etc.).
- **Procedencia de Evidencias:** Se asigna `evidence_source = "docker_live"` para ejecuciones reales en contenedores y `evidence_source = "synthetic_fixture"` para laboratorio determinista.
- **Estado:** **SUBSANADO**

### 2.5. Subtema de Evaluación Humana y Protocolo de Adjudicación (Sección 7)
- **Preservación Íntegra del Acervo:** Se mantuvieron intactas las 54 evaluaciones de E1, 54 de E2 y 22 arbitrajes vinculantes de E3.
- **Desacoplamiento C6:** Separación formal entre `c6_automated_evidence_check` (orquestador algorítmico) y `c6_human_score` (calificación humana). La relación $C_6=2 \implies S=1$ queda categorizada como una heurística del agente sujeta a aprobación del Director de Tesis.
- **Arbitraje Ampliado:** El Árbitro Dirimente E3 puede intervenir ante discrepancias en cualquiera de los criterios ($C_1 \dots C_6$ y $S$).
- **Corrección Terminológica:** Se sustituyó la mención errónea a "Acta A1.3" por "Actividad A1.3 del cronograma de investigación".
- **Estado:** **SUBSANADO**

### 2.6. Estadística Aplicada, F1 Macro y Bootstrap (Sección 8)
- **Cálculo de F1 Macro sin Fuga:** Implementado con `sklearn.metrics` sobre `fault_class_predicted`, penalizando las respuestas ambiguas o fallidas bajo la categoría `UNKNOWN`.
- **Bootstrap por Conglomerados Pareados:** 18 clusters, 1000 réplicas deterministas (`seed = 42`), IC 95% percentil, eliminando la etiqueta errónea "BCa".
- **Pruebas de Friedman y Wilcoxon:** Implementadas con corrección de Holm para comparaciones múltiples y formateo de $p$-values ($p < 0.001$, sin $p=0.000$).
- **Puntaje Compuesto 40/20/20/20:** Umbral de elegibilidad del 70% ($\text{accuracy} \ge 0.70$). En GPU integrada, asigna `PENDING_VRAM_MEASUREMENT` (`puntaje_compuesto = None`) y reporta `subtotal_parcial_sin_vram`, preservando el peso del 20% sin redistribuciones indebidas.
- **Estado:** **SUBSANADO**

### 2.7. Procedimiento de Promoción Controlada (Sección 9)
- Se desarrolló el script `scripts/promote_benchmark_results.py` que implementa las 8 fases del pipeline de promoción:
  1. Staging aislado.
  2. Validación de las 162 combinaciones únicas.
  3. Verificación de distribución exacta (27 emuladas / 135 sintéticas).
  4. Verificación de motor (`live_ollama` obligatorio).
  5. Verificación criptográfica y configuración canónica.
  6. Verificación de consistencia cruzada CSV $\leftrightarrow$ JSONL.
  7. Recálculo de métricas y regeneración de reportes.
  8. Archivación histórica previa con manifiesto SHA-256 y promoción atómica.
- Se implementó la suite de pruebas unitarias `tests/test_promotion_pipeline.py` (5 pruebas, 100% exitosas).
- **Estado:** **SUBSANADO**

---

## 3. INVENTARIO DE ENTREGABLES OBLIGATORIOS GENERADOS

1. `docs/AUDITORIA_CORRECTIVA_PRE_PARTE_3.md` — Auditoría integral y estado de subsanaciones.
2. `docs/MATRIZ_VALIDACION_18_ESCENARIOS.md` — Matriz completa de los 18 escenarios, categorías y ground truth.
3. `docs/VALIDACION_TRAZABILIDAD_FINAL.md` — Validación de trazabilidad SHA-256 y canonical config.
4. `docs/VALIDACION_EVALUACION_HUMANA.md` — Preservación de evaluaciones, arbitraje y rúbrica A1.3.
5. `docs/VALIDACION_ESTADISTICA_FINAL.md` — F1 Macro, bootstrap por clusters y puntaje compuesto.
6. `docs/INFORME_PREPARACION_PARTE_3.md` — Informe de cierre técnico y preparación de ejecución.

---

## 4. RESULTADO DE LA SUITE COMPLETA DE PRUEBAS AUTOMATIZADAS

Se ejecutó la suite consolidada de pruebas automatizadas en el entorno virtual Python 3.12:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_parte2_suite.py tests/test_f1_all_groups.py tests/test_human_eval_kits_integration.py tests/test_promotion_pipeline.py -v
```

```text
============================= test session starts =============================
tests/test_parte2_suite.py .....................                         [ 41%]
tests/test_f1_all_groups.py .......................                      [ 86%]
tests/test_human_eval_kits_integration.py ..                             [ 90%]
tests/test_promotion_pipeline.py .....                                   [100%]

============================= 51 passed in 36.89s =============================
```

**Resultado:** **51 pruebas ejecutadas, 51 aprobadas (100% pass rate), 0 fallos.**

---

## 5. DICTAMEN FINAL Y PROTOCOLO PARA LA PARTE 3/4

Conforme a la regla mandatoria número 8 y la Sección 10 de las instrucciones rectoras:

> **LAS 162 CORRIDAS EXPERIMENTALES DEFINITIVAS NO HAN SIDO EJECUTADAS.**  
> El sistema se encuentra en estado de espera activa, con los contenedores Docker listos, el servidor Ollama con los 3 modelos canónicos verificados físicamente (incluyendo Qwen3-8B digest `500a1f067a9f...`, GLM-4-9B-Chat y Phi-4-mini-instruct), el harness configurado en modo staging y el pipeline de promoción validado.

Quedamos a la espera de la instrucción explícita del usuario para dar inicio a la **PARTE 3/4**.

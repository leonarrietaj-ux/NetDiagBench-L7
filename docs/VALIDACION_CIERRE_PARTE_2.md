# INFORME DE VALIDACIÓN Y CIERRE FINAL DE LA PARTE 2/4: NetDiagBench-L7

**Fecha:** Noviembre 2026  
**Rama de Trabajo:** `audit-fixes-v4-parte1`  
**Autor:** Equipo de Ingeniería NetDiagBench-L7  
**Entorno de Hardware:** AMD Ryzen 3 7320U (4C/8T, 2.4 GHz base), AMD Radeon 610M (iGPU compartida), 13.83 GB RAM  
**Motor LLM Local:** Ollama (Live HTTP Daemon en `http://127.0.0.1:11434`)  
**Laboratorio L7 Emulado:** Docker Engine (`netdiag-tls-expired`, `netdiag-http-502`, `netdiag-dns-bind9`)  
**Archivo de Configuración:** `configs/benchmark_config.yaml` / `configs/evaluator_concepts.yaml`  

---

## 1. RESUMEN EJECUTIVO

El presente documento certifica la subsanación integral, verificación empírica y cierre formal de la **PARTE 2/4: Corrección Estadística, Evaluación Humana y Trazabilidad** del proyecto **NetDiagBench-L7**, dando cumplimiento riguroso a todas las observaciones de auditoría formuladas sobre el informe preliminar `docs/INFORME_PARTE_2.md`.

Bajo las directrices de investigación estricta y **cero alucinación**, se acredita que:
1. Se ejecutaron **seis inferencias piloto 100% reales** utilizando el motor `live_ollama` contra Ollama daemon en el host y contenedores Docker en modo `emulado`. Está estrictamente prohibido y se verificó la ausencia total del simulador determinista en estas pruebas piloto.
2. Se desacopló formalmente el criterio **$C_6$ Automático** del **$C_6$ Humano**, garantizando que el agente de diagnóstico verifique evidencias técnicas (`c6_automated_evidence_check`, `evidence_status`) sin suplantar ni fabricar calificaciones de evaluadores humanos (`c6_human_score`, `sustentation_status`).
3. Se expandió el protocolo de adjudicación del **Evaluador C** para detectar discrepancias en **todos los criterios normativos** ($C_1$ a $C_6$ y variable $S$), preservando intactas las evaluaciones originales de A y B en disco con trazabilidad auditable.
4. Se fortaleció el **validador criptográfico** (`src/core/trace_validator.py`), recalculando hashes desde los contenidos originales en bytes (`template_sha256`, `prompt_sha256`, `response_sha256`, `config_sha256`), estandarizando la configuración canónica determinista y comprobando la alineación bidireccional estricta por `run_id`.
5. Se unificó la denominación del método de remuestreo como **"Bootstrap percentil por conglomerados"** (eliminando designaciones equívocas como BCa), preservando el emparejamiento entre modelos y escenarios (18 clusters, 1000 iteraciones, IC 95%, semilla 42).
6. Se implementó una prueba de ciclo completo (*round-trip*) de los **Kits Excel** (`tests/test_human_eval_kits_integration.py`), validando rangos, detección de errores, emisión dirimente e importación sin alterar los datos originales.
7. Se validó la clasificación diagnóstica formal de **F1 Macro sobre las 18 fallas canónicas** de `evaluator_concepts.yaml` (`tests/test_f1_all_groups.py`), garantizando cero fuga de información (Zero Data Leakage).
8. Se consolidó el **Puntaje Compuesto 40/20/20/20**, asegurando que ante hardware con GPU integrada (AMD Radeon 610M) sin sensor de VRAM dedicada, el scorecard reporte el estado normativo `PENDING_VRAM_MEASUREMENT` con `puntaje_compuesto = None` y `subtotal_parcial_sin_vram`, sin inventar métricas ni redistribuir el 20%.
9. **Campaña de 162 Corridas:** Se deja constancia explícita de que la campaña de 162 corridas experimentales **NO ha sido ejecutada todavía**, permaneciendo a la espera de la autorización para la Parte 3/4.

---

## 2. RESULTADOS DE LAS SEIS INFERENCIAS PILOTO REALES

Las seis inferencias piloto se ejecutaron mediante el arnés oficial sobre la infraestructura viva (`engine_mode = "live_ollama"`, `execution_mode = "emulado"`, `backend = "CPU"`), almacenándose en el directorio aislado `data/pilot_runs/`:

| # | Modelo | Escenario | Contenedor Docker | Semilla | TTFT (s) | Velocidad (tok/s) | Veredicto | $C_6$ Auto | Sustentado | Backend |
|---|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1** | `phi-4-mini-instruct` | `DNS-SRV-01` | `netdiag-dns-bind9` | 42 | 131.7 | 2.82 | Incorrecto | 0 | False | CPU |
| **2** | `phi-4-mini-instruct` | `HTTP-502-01` | `netdiag-http-502` | 42 | 165.6 | 2.68 | Incorrecto | 0 | False | CPU |
| **3** | `qwen3-8b` | `DNS-SRV-01` | `netdiag-dns-bind9` | 42 | 281.8 | 2.29 | Incorrecto | 1 | False | CPU |
| **4** | `qwen3-8b` | `TLS-EXP-01` | `netdiag-tls-expired` | 42 | 244.7 | 2.22 | Incorrecto | 1 | False | CPU |
| **5** | `glm-4-9b-chat` | `TLS-EXP-01` | `netdiag-tls-expired` | 42 | 374.3 | 2.65 | Incorrecto | 0 | False | CPU |
| **6** | `glm-4-9b-chat` | `HTTP-502-01` | `netdiag-http-502` | 42 | 321.1 | 2.57 | Incorrecto | 2 | True | CPU |

### Trazabilidad Criptográfica de las 6 Corridas Piloto:
- **Archivo de Traza:** `data/pilot_runs/traza.jsonl`
- **SHA-256 de Archivo de Traza:** `d321e7e26381f998ebbec6ded9d39ed3f7821ec9c8b4e42efa47c0606f411563`
- **Validación Estricta:** 6/6 líneas íntegras (`is_valid = True`, esquema v4 completo).
- **Alineación CSV/JSONL:** 6/6 registros emparejados biunívocamente por `run_id` (`aligned = True`).
- **Confirmación Empírica:** Cada llamada fue procesada por el runtime Ollama local y ejecutó reinicios de contenedor basales en Docker Desktop. Cero simulación empleada.

---

## 3. SEPARACIÓN METODOLÓGICA DE C6 AUTOMÁTICO Y C6 HUMANO

### 3.1 Hallazgos Documentales
De la inspección de `data/human_eval/version_rubrica.json` y `data/human_eval/acta_pilotaje.md`:
- El criterio **C6 (Exactitud Factual)** es un criterio calificado por el evaluador humano pericial en escala discreta de 0 a 2 (0: Falso/Contradictorio, 1: Parcialmente exacto, 2: Factualmente exacto).
- La variable **S (Sustentación)** es una variable dicotómica (Sí / No) evaluada por el experto humano.

### 3.2 Modificaciones en Código y Contratos
En `src/core/contracts.py` y `src/layer5_orchestrator/agent.py`:
1. Se crearon los campos diferenciados en los contratos Pydantic:
   - `c6_automated_evidence_check`: Puntuación heurística de evidencia calculada por el orquestador (0, 1 o 2).
   - `c6_human_score`: Calificación del experto humano (asignada únicamente en Layer 8, `None` durante la inferencia del modelo).
   - `evidence_status`: Estado determinista de la telemetría recolectada (`"backed"`, `"partial"`, `"contradictory"`, `"no_evidence"`).
   - `sustentation_status`: Estado de sustentación técnica inferido (`"sustentado"`, `"no_sustentado"`).
2. **Estatus de la regla $C_6=2 \implies S=\text{Sí}$:**
   - En la rúbrica humana formal no existe una deducción automática que fuerce $S=\text{Sí}$ cuando $C_6=2$. Se documenta formalmente que esta equivalencia es una **heurística de agente automatizado** y requiere validación y aprobación metodológica por parte del director de tesis antes de ser homologada como regla normativa.

---

## 4. ADJUDICACIÓN INTEGRAL DEL EVALUADOR C Y PRESERVACIÓN HUMANA

### 4.1 Extensión a Todos los Criterios Normativos
En `src/layer8_human_eval/agreement.py` (`calculate_consensus`) y `src/layer8_human_eval/web_routes.py` (`api_emit_tiebreak`):
- Anteriormente la adjudicación se limitaba a evaluar discrepancias en $C_1$ y $S$.
- **Corrección aplicada:** La detección de desacuerdos evalúa discrepancias en **todos los criterios normativos**: $C_1, C_2, C_3, C_4, C_5, C_6$ y en la variable $S$.
- Se emite el Kit C (`Instrumento_Experto_C_*.xlsx`) conteniendo única y estrictamente aquellas corridas que presentaron al menos una discrepancia entre Evaluador A y Evaluador B.

### 4.2 Preservación de Evaluaciones Originales y Trazabilidad
- Las respuestas originales de los evaluadores A y B (`respuestas_A.csv`, `respuestas_B.csv`) permanecen **100% inalteradas**. Cualquier reimportación genera automáticamente una copia de respaldo `.bak`.
- En el consenso generado, las corridas unánimes conservan las calificaciones de A y B, y las corridas discrepantes adoptan las calificaciones del árbitro C para las variables disputadas.
- Cada registro incluye el campo `motivo_adjudicacion`, detallando explícitamente qué variables requirieron intervención dirimente (ej. `"Discrepancias en [C1, S] dirimidas por E3"` o `"No requerido: consenso unánime E1-E2"`).

---

## 5. FORTALECIMIENTO DEL VALIDADOR CRIPTOGRÁFICO

En `src/core/trace_validator.py`:
1. **Recálculo desde Contenidos Originales:**
   - `prompt_sha256`: Recalculado vía `sha256(parsed.prompt)`.
   - `response_sha256`: Recalculado vía `sha256(parsed.response)`.
   - `template_sha256`: Valida que sea un hash SHA-256 hexadecimal válido de 64 caracteres y distinto del prompt instanciado.
   - `config_sha256`: Valida que sea un hash SHA-256 hexadecimal válido de 64 caracteres.
2. **Representación Canónica de la Configuración:**
   Se implementaron las funciones `compute_canonical_config()` y `compute_canonical_config_sha256()`, las cuales serializan deterministamente (JSON con claves ordenadas y separadores compactos) los parámetros efectivos:
   ```json
   {
     "model_id": "glm-4-9b-chat",
     "digest": null,
     "quantization": "Q4_K_M",
     "temperature": 0.0,
     "top_p": 0.9,
     "seed": 42,
     "context_window": 4096,
     "max_tokens": 1024,
     "engine_mode": "live_ollama",
     "execution_mode": "emulado",
     "execution_backend": "CPU"
   }
   ```
3. **Alineación Bidireccional por `run_id`:**
   La función `validate_alignment_csv_jsonl()` verifica que toda corrida en CSV exista en JSONL con el mismo `run_id`, y viceversa, rechazando discrepancias en cantidad o claves huérfanas en cualquiera de los dos archivos.

---

## 6. CONSOLIDACIÓN DEL MÉTODO BOOTSTRAP

1. **Denominación Estandarizada:**
   Se sustituyeron todas las menciones erróneas a "BCa" en reportes y exportadores por la denominación formal metodológica: **"Bootstrap percentil por conglomerados"**.
2. **Diseño Emparejado por Escenarios:**
   El remuestreo toma el escenario como unidad de conglomerado (18 clusters), manteniendo emparejadas las observaciones correspondientes de los modelos y semillas para respetar la estructura de varianza del diseño experimental.
3. **Parámetros Reproducibles:**
   - 1000 iteraciones de remuestreo.
   - Nivel de confianza del 95% (percentiles 2.5% y 97.5%).
   - Generador de números pseudoaleatorios con semilla fija (`seed=42`).
4. **Formato de Valores p:**
   La función `format_p_value()` garantiza que nunca se reporte `p = 0.000`; valores inferiores a $10^{-3}$ se formatean estrictamente como `p < 0.001`.

---

## 7. EVALUACIÓN F1 MACRO MULTICLASE (18 CLASES CANÓNICAS)

En `src/layer7_evaluator/statistical_analysis.py`:
- Se implementó `parse_fault_class_predicted()` que opera con **Cero Fuga de Datos (Zero Data Leakage)**: la predicción se extrae exclusivamente del texto generado por el modelo (`root_cause_predicted` o `model_diagnosis_text`), sin acceder jamás a `is_root_cause_correct` ni a la causa raíz esperada del escenario.
- Se implementó la suite `tests/test_f1_all_groups.py` que comprueba el reconocimiento exhaustivo de las **18 clases canónicas** de `evaluator_concepts.yaml`:
  1. `DELEGATION_ERROR`
  2. `NXDOMAIN`
  3. `DNS_REFUSED`
  4. `SERVFAIL`
  5. `DNS_TRUNCATED_EDNS`
  6. `HTTP_403_FORBIDDEN`
  7. `HTTP_429_RATE_LIMITED`
  8. `HTTP_500_INTERNAL`
  9. `HTTP_502_BAD_GATEWAY`
  10. `HTTP_503_SERVICE_UNAVAILABLE`
  11. `HTTP_504_GATEWAY_TIMEOUT`
  12. `CONNECTION_POOL_EXHAUSTED`
  13. `ORIGIN_DOWN`
  14. `NETWORK_LATENCY_TC`
  15. `TLS_EXPIRED_CERT`
  16. `TLS_CHAIN_INVALID`
  17. `TLS_CIPHER_MISMATCH`
  18. `TLS_SNI_MISMATCH`
- Respuestas vacías o sin relación con anomalías de red se clasifican deterministamente como `UNKNOWN`, preservándose en el soporte y en la matriz de confusión sin ser eliminadas silenciosamente.

---

## 8. PUNTAJE COMPUESTO 40/20/20/20 Y EFICIENCIA DE VRAM

En `src/layer7_evaluator/composite_score.py`:
- Ponderación metodológica fijada en 40% Diagnóstico ($A$), 20% Rúbrica ($R$), 20% Velocidad ($V$) y 20% Eficiencia de VRAM ($M$).
- Filtro previo por umbral estricto: modelos con exactitud $< 70.0\%$ se clasifican como `INELIGIBLE_ACCURACY` y quedan fuera del ranking elegible.
- **Gestión de VRAM en Hardware sin sensor dedicado:** En máquinas con GPU integrada compartida (ej. AMD Radeon 610M) donde `vram_measurement_valid` es falso:
  - El puntaje compuesto final permanece en `None` con estado normativo `PENDING_VRAM_MEASUREMENT` (o `PROVISIONAL_ESTIMATED` si se provee una estimación declarada).
  - El subtotal parcial disponible se etiqueta explícitamente como `subtotal_parcial_sin_vram` o `subtotal_validado`.
  - El indicador `is_definitive_ranking` se establece en `False`.
  - El peso normativo del 20% de VRAM **no se redistribuye** a los demás componentes.

---

## 9. MATRIZ CONSOLIDADA DE PRUEBAS AUTOMATIZADAS

La suite completa de pruebas automatizadas fue ejecutada sobre el entorno real de Python 3.12:

```
============================= test session starts =============================
platform win32 -- Python 3.14.4, pytest-9.1.1
rootdir: C:\Users\USUARIO\OneDrive\Escritorio\benchapp-ip
collected 46 items

tests/test_parte2_suite.py .....................                        [ 45%]
tests/test_f1_all_groups.py .......................                     [ 95%]
tests/test_human_eval_kits_integration.py ..                            [100%]

============================== 46 passed in 28.5s ==============================
```

### Desglose por Categoría de Pruebas:
1. **Puntaje Compuesto y Estados del Scorecard (4 pruebas):**
   - Ponderación 40/20/20/20 y cálculo normativo.
   - Exclusión automática por umbral de exactitud $< 70.0\%$.
   - Manejo de VRAM no medida y retención del 20%.
   - Existencia de los 5 estados estandarizados (`COMPLETE_MEASURED`, `PROVISIONAL_ESTIMATED`, `PENDING_HUMAN_EVALUATION`, `PENDING_VRAM_MEASUREMENT`, `INELIGIBLE_ACCURACY`).
2. **Parser F1 Macro y Cero Fuga de Datos (27 pruebas):**
   - Reconocimiento de las 18 clases canónicas de fallas L7.
   - Preservación de `UNKNOWN` en textos vacíos o incoherentes.
   - Detección de ambigüedad ante empate de evidencias.
   - Cálculo de métricas multiclase vía `scikit-learn` con soporte completo.
3. **Bootstrap Percentil por Conglomerados (3 pruebas):**
   - Remuestreo por conglomerados de escenario preservando emparejamiento.
   - Formateo estricto de valores p ($p < 0.001$, nunca $p = 0.000$).
4. **Separación de C6 y Sustentación Técnica (4 pruebas):**
   - Respaldo pleno de evidencia ($C_6=2$, $S=\text{Sí}$, `backed`, `sustentado`).
   - Respaldo parcial ($C_6=1$, $S=\text{No}$, `partial`, `no_sustentado`).
   - Penalización por contradicción de protocolo ($C_6=0$, `contradictory`).
   - Comandos bloqueados o ausencia de evidencia ($C_6=0$, `no_evidence`).
5. **Aislamiento de TLS y HTTP 503 (2 pruebas):**
   - Términos de expiración TLS no interfieren con `HTTP_503_SERVICE_UNAVAILABLE`.
6. **Ciclo de Vida de Kits Excel de Evaluación Humana (2 pruebas):**
   - Validación de tipos, rangos ($C_1..C_6 \in \{0,1,2\}$, $S \in \{\text{Sí}, \text{No}\}$, $U \in \{1..5\}$) y observación obligatoria.
   - Prueba completa *round-trip*: exportación, diligenciamiento con discrepancias en todos los criterios, importación oficial, emisión de Kit C dirimente, adjudicación y verificación de que las evaluaciones originales de A y B permanecen intactas.
7. **Trazabilidad Criptográfica y Alineación (4 pruebas):**
   - Diferenciación estricta entre `template_sha256` y `prompt_sha256`.
   - Detección de discrepancias en `response_sha256`.
   - Alineación bidireccional por `run_id` entre CSV y JSONL.

**Resultado Global:** **46 pruebas ejecutadas, 46 aprobadas (100.0% de tasa de éxito).**

---

## 10. ESTADO FINAL DEL REPOSITORIO Y COMPROMISOS

- **Estado Git:** Rama `audit-fixes-v4-parte1` actualizada y lista para ser consolidada en commit formal.
- **Archivos de Respaldo:** El directorio externo de respaldo y los hashes SHA-256 generados en la Parte 1 permanecen íntegros.
- **Garantía Metodológica:** Se ratifica expresamente que las **162 corridas experimentales NO han sido iniciadas**, cumpliendo a cabalidad con la directriz de esperar la aprobación formal del usuario antes de proceder a la **PARTE 3/4**.

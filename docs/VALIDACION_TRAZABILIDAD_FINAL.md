# VALIDACIÓN DE TRAZABILIDAD CRIPTOGRÁFICA Y ALINEACIÓN DE DATOS

**Proyecto:** NetDiagBench-L7 — Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama:** `audit-fixes-v5`  
**Estado:** **SUBSANADO**

---

## 1. PRINCIPIOS DE TRAZABILIDAD CRIPTOGRÁFICA

Para garantizar la reproducibilidad científica, la inmutabilidad de los registros y la auditoría forense de los experimentos, NetDiagBench-L7 implementa una cadena de custodia criptográfica basada en SHA-256.

Cada inferencia ejecutada en el benchmark genera una traza unívoca que documenta:
1. `template_sha256`: Hash SHA-256 de la plantilla de prompt Jinja2 utilizada.
2. `prompt_sha256`: Hash SHA-256 recalculado directamente a partir del texto del prompt efectivamente enviado a Ollama.
3. `response_sha256`: Hash SHA-256 recalculado directamente a partir del texto bruto de la respuesta generada por el LLM.
4. `config_sha256`: Hash SHA-256 canónico derivado de los hiperparámetros operativos de inferencia.

---

## 2. CANONICAL CONFIGURATION HASH

El validador de trazas (`src/core/trace_validator.py`) y el motor de ejecución (`src/layer4_execution/harness.py`) implementan la función `compute_canonical_config_sha256`, la cual normaliza y serializa los parámetros efectivos de la invocación de Ollama en formato JSON determinista (claves ordenadas alfabéticamente, separadores estándar sin espacios redundantes):

```python
canonical_dict = {
    "backend": "ollama",
    "model": model_name,
    "num_ctx": 32768,
    "num_predict": 1024,
    "repeat_penalty": 1.1,
    "seed": seed,
    "temperature": 0.0,
    "timeout": 120,
    "top_p": 0.9,
}
# Serialización determinista:
json_bytes = json.dumps(canonical_dict, sort_keys=True, separators=(",", ":")).encode("utf-8")
config_sha256 = hashlib.sha256(json_bytes).hexdigest()
```

Esto impide cualquier variación oculta de temperatura, semillas o límites de ventana de contexto entre ejecuciones.

---

## 3. ALINEACIÓN BIDIRECCIONAL CSV $\leftrightarrow$ JSONL POR `run_id`

Para evitar desincronizaciones entre el archivo tabular de resultados consolidados (`resultados.csv`) y el archivo de auditoría forense (`traza.jsonl`), se formalizó el identificador único `run_id`:

$$\text{run\_id} = \{\text{model\_id}\}\_\{\text{scenario\_id}\}\_\text{s}\{\text{seed}\}\_\text{r}\{\text{repetition}\}$$

### Reglas de Validación Bidireccional:
1. **Completitud Inyectiva ($CSV \to JSONL$):** Toda fila presente en el CSV debe poseer una entrada homóloga en el JSONL con el mismo `run_id`.
2. **Completitud Sobreyectiva ($JSONL \to CSV$):** No pueden existir trazas huérfanas en el JSONL que no se encuentren debidamente catalogadas en el CSV.
3. **Consistencia de Valores Clave:**
   - `model_id` en CSV coincide exactamente con `model_id` en JSONL.
   - `scenario_id` en CSV coincide exactamente con `scenario_id` en JSONL.
   - `seed` en CSV coincide exactamente con `seed` en JSONL.
   - Las métricas de tiempo (`ttft_s`, `latency_s`) y tokens extraídos coinciden con una tolerancia máxima de redondeo menor a $10^{-4}$.

---

## 4. EVIDENCIA DE VALIDACIÓN EN PRUEBAS PILOTO REALES

Durante la validación de las 6 inferencias reales ejecutadas con Ollama en vivo sobre los contenedores Docker (`data/pilot_runs/`):
- `data/pilot_runs/resultados_piloto.csv` (6 filas)
- `data/pilot_runs/traza.jsonl` (6 registros JSONL)

El validador criptográfico `TraceValidator.validate_alignment_csv_jsonl` y `validate_trace_file` arrojó:
- **Trazas validadas:** 6/6 (100% de hashes recalculados desde texto fuente con coincidencia exacta).
- **Alineación CSV $\leftrightarrow$ JSONL:** 6/6 pares coincidentes por `run_id`.
- **Hash de la corrida de pilotos:** `d321e7e26381f998ebbec6ded9d39ed3f7821ec9c8b4e42efa47c0606f411563`.

Adicionalmente, el pipeline de promoción (`scripts/promote_benchmark_results.py`) valida automáticamente estas reglas antes de autorizar cualquier promoción de staging a producción.

**Estado:** **SUBSANADO**

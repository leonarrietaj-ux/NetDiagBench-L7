# INFORME DE CONCILIACIÓN Y VALIDACIÓN DE TRAZAS JSONL

## NetDiagBench-L7 v1.0.0 (Fase 6 - Auditoría y Subsanación v3)

**Fecha:** Noviembre 2026  
**Responsable:** Especialista en Trazabilidad y MLOps  
**Estado:** Conciliación Criptográfica y Estructural Completa  

---

### 1. Resumen Ejecutivo y Archivos de Trazas

El sistema almacena la ejecución diagnóstica detallada paso a paso en formato JSON Lines (`.jsonl`). Se auditó la totalidad de archivos de trazas existentes en el repositorio:

| Archivo | Total Líneas | Estado | Función / Alcance |
|---|---:|---|---|
| `entrega_tecnica/E_dataset_resultados/traza.jsonl` | 162 | **100% Válido** | **Traza canónica oficial** de la terna ($3 \times 18 \times 3$). |
| `entrega_tecnica/G_evidencias_estadisticas_trazabilidad/traza.jsonl`| 162 | **100% Válido** | Espejo de entrega técnica para reproducibilidad. |
| `data/benchmark_results/traza.jsonl` | 241 | **100% Válido** | Bitácora de desarrollo completa (terna + exploratorio + reintentos). |
| `data/runs/{model_id}/{scenario}_s{seed}_r1_traza.jsonl` | 1 c/u | **100% Válido** | Artefactos individuales por corrida para inspección aislada. |

---

### 2. Conciliación y Desglose de Líneas (241 vs. 162)

La aparente discrepancia numérica entre el archivo histórico de 241 líneas y el conjunto canónico de 162 líneas obedece a una separación formal de alcances experimentales:

```
Total en data/benchmark_results/traza.jsonl: 241 líneas
  ├── Corridas oficiales canónicas (3 modelos × 18 escenarios × 3 semillas): 162 líneas
  │     ├── qwen3-8b: 54 líneas
  │     ├── glm-4-9b-chat: 54 líneas
  │     └── phi-4-mini-instruct: 54 líneas
  ├── Conjunto exploratorio de modelo ultraligero (smollm-1b): 54 líneas
  └── Reintentos de calibración de prompts en desarrollo: 25 líneas
        ├── glm-4-9b-chat: 6 líneas
        └── phi-4-mini-instruct: 19 líneas
```

**Conclusión:** El dataset canónico de 162 filas no tiene duplicados ni omisiones. Las 25 corridas adicionales corresponden a re-ejecuciones de calibración en fase de depuración que fueron descartadas de la terna final.

---

### 3. Actualización Normativa del Esquema TraceEntryContract

En `src/core/trace_validator.py`, se implementaron las siguientes subsanaciones técnicas:

1. **Separación de `template_sha256` y `prompt_sha256`:**
   - `template_sha256`: Hash criptográfico SHA-256 de la plantilla base Jinja2 (`system_prompt.j2`). Permite verificar la inalterabilidad de la plantilla del prompt.
   - `prompt_sha256`: Hash criptográfico SHA-256 del texto final instanciado con las variables contextuales de cada escenario.
2. **Telemetría de VRAM (`vram_peak_gb`):**
   - El contrato `TraceEntryContract` ahora admite formalmente `vram_peak_gb: float | None = None`.
   - En la plataforma de pruebas con GPU integrada AMD Radeon 610M (memoria compartida, sin sensor físico dedicado NVML), el pico se registra como `null` en lugar de inyectar valores teóricos o declarativos ficticios.
3. **Validación de Correspondencia de Pasos de Herramientas:**
   - Se valida estrictamente que `len(tools_called) == len(outputs) == len(return_codes)`.

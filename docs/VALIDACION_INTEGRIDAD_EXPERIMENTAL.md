# VALIDACIÓN DE INTEGRIDAD EXPERIMENTAL Y TRAZABILIDAD — NetDiagBench-L7

**Fecha:** 2026-11-08T22:02:10.928949+00:00  
**Rama:** `audit-fixes-v5`  
**Campaña:** 162 Corridas Oficiales de Inferencia Viva con Ollama.

---

## 1. Verificación de Invarianza Experimental

| Elemento | Condición Verificada | Evidencia / Hash |
|---|:---:|---|
| **Total Corridas** | 162 / 162 lógicas | 3 modelos × 18 escenarios × 3 semillas en `recalificacion_auditada.csv`. |
| **Modelos Evaluados** | 3 modelos congelados | `glm-4-9b-chat`, `qwen3-8b`, `phi-4-mini-instruct`. |
| **Semillas Oficiales** | `[42, 1337, 2026]` | 54 corridas por semilla, orden pseudoaleatorio congelado. |
| **Escenarios** | 18 escenarios normativos | 3 emulados Docker (`TLS-EXP-01`, `HTTP-502-01`, `DNS-SRV-01`) + 15 sintéticos de laboratorio. |
| **Hiperparámetros** | Congelados | `temperature = 0.0`, `num_ctx = 8192`, `top_p = 0.9`, `max_tokens = 1024`. |
| **Alineación CSV/JSONL** | 100% Coincidente | 162 registros en CSV alineados con 162 sesiones en `traza.jsonl`. |
| **Trazabilidad Criptográfica** | Intacta | Hashes SHA-256 independientes para `prompt`, `response` y `config`. |
| **Ausencia de Simulación** | Verificada | Cero datos sintéticos; inferencias 100% vivas sobre Ollama local. |

---

## 2. Reconciliación de Manifiesto y Metadatos de Cuantización

- **Escenarios en `manifest.json`:** Reconciliados formalmente para listar con exactitud los 18 escenarios utilizados, eliminando etiquetas disonantes de pruebas preliminares.
- **Cuantización de GLM-4-9B-Chat:**
  - Tag registrado en Ollama y `configs/models.yaml`: `glm4:9b-chat-q4_K_M`.
  - Cuantización interna efectiva del blob GGUF: `Q4_0`.
  - Digest SHA-256 inalterado: `5b699761eca535dc55047ad9d2dbf54e3b8697709419ef78a70503ed4bfbcf44`.
  - Resolución: Se documenta la discrepancia sin alterar la identificación física del modelo.

# VALIDACIÓN DE LA RÚBRICA VRAM ESTIMADA — NetDiagBench-L7

**Fecha:** 2026-11-08T21:15:22.629320+00:00  
**Rama:** `audit-fixes-v5`  
**Referencia:** Ponderación multicriterio 40/20/20/20 conforme a `configs/models.yaml` y la auditoría estadística.

---

## 1. Justificación Metodológica y Eliminación del Valor Genérico 5.0 GB

En fases preliminares, ante la ausencia de un sensor físico de hardware dedicado en GPUs integradas (UMA Radeon 610M compartida con memoria del sistema), el arnés recurría a un valor de contingencia genérico de `5.0 GB` para todos los modelos. Esto distorsionaba la evaluación del criterio de eficiencia de recursos (20% del puntaje compuesto).

Conforme a la auditoría normativa:
1. Se ha eliminado por completo el valor genérico `5.0 GB`.
2. Se implementa una estricta jerarquía de resolución de VRAM:
   - **Prioridad 1:** Medición física real de telemetría (reservada exclusivamente a sensores NVML/nvidia-smi verificados).
   - **Prioridad 2:** Estimación específica de VRAM con procedencia verificable (`vram_estimated_gb`).
   - **Prioridad 3:** VRAM declarada en `configs/models.yaml` mediante `approx_vram_gb` (`OFFICIAL_DECLARED_VRAM_GB`).
   - **Prioridad 4:** Si ninguno está disponible, registrar `NA`.

---

## 2. Parámetros Oficiales Congelados y Ponderaciones Matemáticas

Los valores normativos oficiales por modelo son:

| Modelo | Identificador | Cuantización | VRAM Declarada / Estimada | Factor de Eficiencia ($M$) | Puntaje Ponderado Estimado (20%) |
|---|---|:---:|:---:|:---:|:---:|
| **Phi-4-mini-instruct** | `phi-4-mini-instruct` | Q4_K_M | **2.8 GB** | $2.8 / 2.8 = 1.0000$ | **0.2000** |
| **Qwen3-8B** | `qwen3-8b` | Q4_K_M | **5.5 GB** | $2.8 / 5.5 = 0.5091$ | **0.1018** |
| **GLM-4-9B-Chat** | `glm-4-9b-chat` | Q4_K_M | **5.9 GB** | $2.8 / 5.9 = 0.4746$ | **0.0949** |

### Fórmula Normativa Aplicada:
$$M = \frac{\min(VRAM_{\text{modelos}})}{VRAM_{\text{modelo}}} = \frac{2.8}{VRAM_{\text{modelo}}}$$
$$\text{puntaje\_vram\_estimado} = 0.20 \times M$$

---

## 3. Condiciones Técnicas Verificadas en el Código

En `src/layer7_evaluator/composite_score.py` y `statistical_analysis.py`:
- `vram_peak_gb = null`: Se confirma que no existe medición física dedicada válida en el hardware anfitrión.
- `vram_measurement_valid = false`: La bandera de validez de sensor físico permanece en `False`.
- `vram_status = "declared"`: El estado de procedencia refleja correctamente que los valores provienen del perfil congelado.
- `puntaje_vram = null`: El puntaje definitivo medido permanece reservado para mediciones físicas reales.
- `puntaje_vram_estimado`: Asignado exactamente a `0.0949` (GLM), `0.1018` (Qwen), y `0.2000` (Phi).
- `puntaje_compuesto_provisional`: Calculado con los cuatro componentes (40/20/20/20) sin redistribuir el peso del 20% a los otros factores.

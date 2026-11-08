# VALIDACIÓN DE LA RÚBRICA VRAM Y PROCEDENCIA DE HARDWARE
## NetDiagBench-L7: Evaluación de Eficiencia Computacional en SLMs Locales

**Fecha:** 2026-11-08  
**Rama:** `audit-fixes-v5`  
**Fase:** PARTE 4/4 — Integración Definitiva  

---

### 1. Marco Metodológico y Procedencia de Datos

El protocolo experimental de NetDiagBench-L7 evalúa tres modelos de lenguaje pequeños (SLMs) ejecutados en el runtime local de Ollama:
1. **GLM-4-9B-Chat** (Cuantización efectiva `Q4_0`, 9.4B parámetros)
2. **Qwen3-8B** (Cuantización `Q4_K_M`, 8.2B parámetros)
3. **Phi-4-mini-instruct** (Cuantización `Q4_K_M`, 3.8B parámetros)

#### Procedencia de los Valores de VRAM
Durante la auditoría técnica de la campaña de 162 corridas oficiales, se constató que la estación de pruebas física dispone de una arquitectura gráfica integrada AMD Radeon 610M (UMA: Unified Memory Architecture), donde la memoria gráfica se asigna dinámicamente desde la RAM principal del sistema (DDR5 LPDDR5). Al no existir un controlador NVML dedicado de GPU discreta ni un sensor de hardware físico independiente:
* Se prohíbe terminantemente introducir valores genéricos arbitrarios (como el valor ficticio de `5.0 GB` previamente asignado).
* Se establece estrictamente el estado formal de telemetría:
  * `vram_peak_gb = null` (sin medición física directa dedicada).
  * `vram_measurement_valid = false`.
  * `vram_status = declared`.
* La evaluación de la eficiencia de memoria se realiza a través de los valores de VRAM declarada/estimada en los metadatos oficiales del proyecto ([configs/models.yaml](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/configs/models.yaml)).

---

### 2. Valores Oficiales de VRAM Declarada y Puntajes Ponderados

Conforme a la jerarquía normativa aprobada en [composite_score.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/src/layer7_evaluator/composite_score.py), se utilizan los siguientes valores específicos:

| Modelo | Arquitectura / Familia | Parámetros | Cuantización | VRAM Declarada/Estimada ($VRAM_m$) | Factor de Escala ($M$) | Puntaje VRAM Ponderado ($S_{VRAM}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GLM-4-9B-Chat** | `chatglm` | 9.4B | `Q4_0` | **5.9 GB** | $2.8 / 5.9 = 0.4746$ | **0.0949** |
| **Qwen3-8B** | `qwen3` | 8.2B | `Q4_K_M` | **5.5 GB** | $2.8 / 5.5 = 0.5091$ | **0.1018** |
| **Phi-4-mini-instruct** | `phi3` | 3.8B | `Q4_K_M` | **2.8 GB** | $2.8 / 2.8 = 1.0000$ | **0.2000** |

#### Formulación Matemática Aprobada:
$$M = \frac{\min(VRAM_{\text{modelos}})}{VRAM_m} = \frac{2.8}{VRAM_m}$$
$$S_{VRAM} = 0.20 \times M$$

Donde:
* $\min(VRAM_{\text{modelos}}) = 2.8\text{ GB}$ (correspondiente a Phi-4-mini-instruct).
* El componente VRAM representa exactamente el **20.0%** de la ponderación multicriterio total (40% Diagnóstico, 20% Rúbrica Humana, 20% Velocidad, 20% VRAM).

---

### 3. Integración en el Cuadro de Mando y Carácter Provisional

1. **Ausencia de Redistribución:** En ningún caso el 20% correspondiente a VRAM se redistribuye a otros componentes ante la falta de sensor físico dedicado.
2. **Puntaje Compuesto Provisional:** Al basarse en VRAM declarada/estimada, el puntaje multicriterio final retiene la denominación normativa de **Puntaje Compuesto Provisional** (`PROVISIONAL_ESTIMATED`), distinguiéndolo transparentemente de un puntaje con telemetría física de laboratorio (`COMPLETE_MEASURED`).
3. **Consistencia en Todos los Artefactos:** Los valores `0.0949`, `0.1018` y `0.2000` están completamente sincronizados en el backend de evaluación ([composite_score.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/src/layer7_evaluator/composite_score.py)), el dataset canónico ([resultados.csv](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/resultados.csv)), los reportes generados ([informe_modelos_seleccionados.json](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/informe_modelos_seleccionados.json), [benchmark_l7_consolidado.xlsx](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/benchmark_l7_consolidado.xlsx), [informe_consolidado.html](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/data/benchmark_results/informe_consolidado.html)) y la documentación oficial del benchmark.

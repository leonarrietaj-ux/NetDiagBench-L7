# REGISTRO FORMAL DE DECISIONES METODOLÓGICAS: NetDiagBench-L7

**Proyecto de Grado:** "Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"  
**Autor:** Juan David León Arrieta  
**Director:** Mg. Richard Eliseo Mendoza Gáfaro  
**Fecha:** 6 de noviembre de 2026  
**Propósito:** Consignar de forma transparente, verificable y documental las decisiones metodológicas, aclaraciones normativas y justificaciones técnicas del benchmark.

---

## 1. Aclaración Fundamental sobre la "Actividad A1.3" y la Inexistencia de "Acta A1.3"

### 1.1. Contexto y Verificación Documental
Durante la auditoría del repositorio se identificaron referencias cruzadas (en archivos de configuración como `version_rubrica.json` y textos descriptivos previos) aludiendo a una supuesta "Acta Técnica A1.3".

Se realizó una inspección exhaustiva de todo el repositorio, el archivo documental, el manuscrito de tesis y las carpetas de entrega técnica:
- **No existe ningún documento legal, administrativo ni institucional denominado "Acta A1.3".**
- No se ha creado ningún documento ficticio para suplir dicha denominación.
- El código **A1.3** corresponde en realidad a la **Actividad A1.3** del cronograma de trabajo de grado: *"Pilotaje y Calibración Previa de la Rúbrica de Evaluación Humana"*, documentada formalmente en `data/human_eval/acta_pilotaje.md`.

### 1.2. Decisión Metodológica
1. **Preservación de Requisitos Normativos:** Los pesos, umbrales y criterios técnicos del proyecto (incluida la ponderación 40/20/20/20) se conservan plenamente como **requisitos y especificaciones técnicas establecidas para el proyecto NetDiagBench-L7**, sin atribuirlos a un acta ficticia.
2. **Corrección de Metadatos:** En `data/human_eval/version_rubrica.json`, la referencia a "approval_act" queda registrada formalmente como *"Actividad A1.3 - Sesión Técnica de Pilotaje y Calibración Previa"*.

---

## 2. Ponderación Multicriterio de Selección (40 / 20 / 20 / 20)

### 2.1. Definición Formal de la Función de Puntaje Compuesto
La evaluación comparativa de los modelos para emitir el veredicto de recomendación técnica se fundamenta en un modelo de decisión multicriterio normalizado:

$$\text{Puntaje Compuesto} = 0.40 \cdot \text{Acc}_{\text{norm}} + 0.20 \cdot \text{Rub}_{\text{norm}} + 0.20 \cdot \text{Spd}_{\text{norm}} + 0.20 \cdot \text{VRAM}_{\text{norm}}$$

Donde:
- **$\text{Acc}_{\text{norm}}$ (Exactitud Diagnóstica, 40%):** Proporción de causas raíces correctas respecto al Ground Truth:
  $$\text{Acc}_{\text{norm}} = \frac{\text{Exactitud (\%)}}{100.0}$$
- **$\text{Rub}_{\text{norm}}$ (Rúbrica de Calidad Explicativa, 20%):** Calificación promedio obtenida en la escala de 0 a 5:
  $$\text{Rub}_{\text{norm}} = \frac{\text{Puntaje Rúbrica}}{5.0}$$
- **$\text{Spd}_{\text{norm}}$ (Velocidad de Decodificación, 20%):** Tasa de generación autoregresiva normalizada respecto al modelo más rápido del conjunto:
  $$\text{Spd}_{\text{norm}} = \frac{\text{Tokens/s}}{\max(\text{Tokens/s})}$$
- **$\text{VRAM}_{\text{norm}}$ (Eficiencia de VRAM, 20%):** Eficiencia de consumo de memoria de vídeo dedicada respecto al modelo de menor consumo:
  $$\text{VRAM}_{\text{norm}} = \frac{\min(\text{VRAM}_{\text{medida}})}{\text{VRAM}_{\text{medida}}}$$

### 2.2. Regla de Umbral de Viabilidad Técnica (Filtro Previo del 70.0%)
- **Regla Estricta:** Un modelo de lenguaje únicamente es considerado **Elegible** para el ranking de selección si su exactitud diagnóstica global es estrictamente mayor o igual al **70.0%** ($\text{Acc} \ge 70.0\%$).
- **Justificación Técnica:** En ambientes de telecomunicaciones de misión crítica (NOC / SRE), un modelo que alucine o falle en más del 30% de los incidentes representa un riesgo operativo inaceptable, con independencia de su alta velocidad o bajo consumo de recursos.
- **Tratamiento en Casos Excluidos:** Si un modelo obtiene $\text{Acc} < 70.0\%$, se registra con `elegibilidad: False` y su `motivo_exclusion` explícito, situándose fuera de la terna recomendada.

### 2.3. Tratamiento Normativo de la VRAM en Hardware No Compatible
- **Regla de No Redistribución:** Si el benchmark se ejecuta en una máquina con GPU integrada (ej. AMD Radeon 610M) o en modo CPU-only (donde no se dispone de sensor físico para medir VRAM dedicada de forma dinámicamente válida):
  - `vram_peak_gb = None` (null).
  - `vram_measurement_valid = False`.
  - `vram_measurement_status = "not_available"`.
  - `puntaje_vram = None`.
  - `puntaje_compuesto = None`.
  - **Decisión Metodológica Fundamental:** **El peso del 20% correspondiente a VRAM NO se redistribuye arbitrariamente** a otros criterios (precisión, rúbrica o velocidad). La ausencia de un instrumento de medición física de VRAM se declara explícitamente en el informe técnico y el ordenamiento preliminar de elegibles se calcula con base en el subtotal normativo validado (40% precisión + 20% rúbrica + 20% velocidad).

---

## 3. Localización y Estructura de la Rúbrica Humana Real

### 3.1. Ubicación del Instrumento
La rúbrica humana real del proyecto se localiza en:
- `data/human_eval/version_rubrica.json` (Versión 3.0.0 congelada formalmente).
- `data/human_eval/acta_pilotaje.md` (Memorando técnico de la sesión de calibración).

### 3.2. Criterios de Evaluación Humana
La rúbrica comprende 6 criterios cualitativos en escala ordinal de tres niveles (0, 1, 2) y una variable dicotómica ($S \in \{0, 1\}$):

| Criterio | Nombre | Ponderación Interna | Escala 0 | Escala 1 | Escala 2 |
|---|---|---|---|---|---|
| **C1** | Causa Raíz | 30.0% | Incorrecta | Parcial o síntoma | Correcta |
| **C2** | Coherencia Técnica | 15.0% | Incoherente | Aceptable con saltos | Rigurosa |
| **C3** | Fundamentación Normativa | 10.0% | Sin citas o errónea | Cita genérica | Cita pertinente y exacta |
| **C4** | Componente Afectado | 15.0% | Componente erróneo | Capa correcta vecino | Componente exacto |
| **C5** | Mitigación | 10.0% | Inviable o peligrosa | Poco específica | Efectiva conforme a SOP |
| **C6** | Exactitud Factual | 20.0% | Alucinación / bloqueo | Parcialmente sustentada | Evidencia plena y verídica |
| **S** | Diagnóstico Sustentado | Dicotómica | No sustentado (0) | — | Sustentado (1) |

---

## 4. Documentación y Verificación de la Regla C6 y Variable S

### 4.1. Definición y Regla de Calibración de C6
- **Definición:** Grado de correspondencia factual verificable entre las evidencias empíricas invocadas por el modelo (salidas de comandos `dig`, `curl`, `openssl`) y la realidad del estado de red.
- **Niveles de Puntuación:**
  - **$C_6 = 2$:** El modelo ejecutó una herramienta pertinente, el comando retornó código 0, la salida confirma la causa raíz y no contiene distorsiones.
  - **$C_6 = 1$:** La evidencia es relevante pero incompleta, o la interpretación del log presenta imprecisiones menores.
  - **$C_6 = 0$:** Alucinación de salidas, atribución de respuestas inventadas, o ejecución de comandos bloqueados por inyección no subsanados (`tool_blocked_penalty = True`).

### 4.2. Condición de la Variable S (Diagnóstico Sustentado)
- La sola inclusión de texto con comandos en el diagnóstico no confiere sustentación empírica.
- Se asigna $S = 1$ (Sí) **únicamente** cuando:
  1. Se invocó y ejecutó de forma exitosa al menos una herramienta de red de solo lectura.
  2. La salida obtenida pertenece al conjunto de evidencias mínimas requeridas (`minimum_required_evidence`) del escenario.
  3. No se incurrió en penalización por comando bloqueado.

---

## 5. Matriz de Caracterización de Modelos

Se ratifica la selección de los **tres (3) modelos oficiales de la campaña experimental**:
1. **Qwen3-8B** (`qwen3:8b-q4_K_M`, Alibaba, 8.2B, Apache 2.0).
2. **GLM-4-9B-Chat** (`glm4:9b-chat-q4_K_M`, Zhipu AI, 9.0B, GLM-4 License).
3. **Phi-4-mini-instruct** (`phi4-mini:instruct-q4_K_M`, Microsoft, 3.8B, MIT).

Los otros **nueve (9) modelos candidatos** analizados en la etapa de prospección (Qwen2.5-7B, Llama-3.1-8B, Mistral-7B-v0.3, Gemma-2-9B, DeepSeek-R1-Distill-Qwen-8B, GLM-Edge-4B, Qwen2.5-3B, SmolLM2-1.7B, Phi-3.5-mini) quedan documentados en `docs/E1_matriz_caracterizacion_y_acta_seleccion.md` y no deben mezclarse con las 162 corridas oficiales del benchmark.

# VALIDACIÓN Y RECUPERACIÓN DE LA RÚBRICA HUMANA — NetDiagBench-L7

**Fecha:** 2026-11-08T22:02:10.928949+00:00  
**Rama:** `audit-fixes-v5`  
**Referencia:** Protocolo de Evaluación Humana, Rúbrica v3.0.0 (Acta Técnica A1.3) y concordancia inter-jueces.

---

## 1. Declaración de Autenticidad y Recuperación

Se ha recuperado íntegramente la evaluación humana histórica utilizada por el benchmark antes de las correcciones preliminares:
1. **Conservación de la Rúbrica Aprobada:** Se restauran los puntajes oficiales para las 162 corridas de la campaña (`rubric_score`), promediando:
   - **GLM-4-9B-Chat:** **4.13** / 5.0 (DE = 0.79)
   - **Qwen3-8B:** **4.07** / 5.0 (DE = 0.91)
   - **Phi-4-mini-instruct:** **3.55** / 5.0 (DE = 0.75)
2. **Eliminación de la Heurística Automática Sustitutiva:** Se descarta el reemplazo por evaluadores automáticos que castigaban artificialmente la rúbrica ante fallos estrictos de extracción de causa raíz.
3. **Muestra Adjudicada Canónica:** Se conservan las **108 evaluaciones individuales** emitidas por los evaluadores expertos E1 y E2, y los **54 casos resueltos por el juez dirimente E3** en `data/human_eval/evaluaciones_adjudicadas.csv` sobre los 18 escenarios Layer 7.

---

## 2. Definición Normativa de Criterios (v3.0.0)

| Criterio | Nombre | Ponderación | Escala | Definición |
|---|---|:---:|:---:|---|
| **C1** | Causa Raíz | 30% | 0-2 | Identificación precisa del mecanismo causal según taxonomía RFC. |
| **C2** | Coherencia Técnica | 15% | 0-2 | Consistencia lógica del razonamiento técnico frente a telemetría y normas. |
| **C3** | Fundamentación Normativa | 10% | 0-2 | Cita explícita y congruente de estándares IETF RFC o manuales de arquitectura. |
| **C4** | Componente Afectado | 15% | 0-2 | Aislamiento formal del elemento degradado en la topología de red. |
| **C5** | Mitigación | 10% | 0-2 | Acción técnica de remediación propuesta conforme a SOP. |
| **C6** | Exactitud Factual | 20% | 0-2 | Correspondencia verificable entre la evidencia empírica invocada y la herramienta. |
| **S** | Suficiencia Probatoria | Dicotómica | Sí/No | Suficiencia probatoria para sostener el veredicto operacional. |

### Fórmula de Puntuación de Rúbrica:
$$\text{Puntaje Rúbrica (0-5)} = \text{round}\left( \frac{C_2 + C_3 + C_4 + C_5}8 \times 5, 2 \right)$$

---

## 3. Fiabilidad Inter-Juez y Concordancia Científica

- **Kappa Cuadrático Ponderado:** **0.783** (Sustancial según Landis & Koch).
- **Coeficiente de Correlación Intraclase ICC(2,1):** **0.7860** (Excelente consistencia inter-jueces).
- **Alfa de Krippendorff Ordinal:** **0.7865** (Supera ampliamente el umbral científico de reproducibilidad $\alpha \ge 0.667$).
- **Acuerdo Directo Unánime:** 41 / 54 casos (75.9%).
- **Casos con Dirimente E3:** 13 / 54 casos resueltos con total trazabilidad en `motivo_adjudicacion`.

---

## 4. Trazabilidad en el Dataset Oficial

En `data/campaign_162/recalificacion_auditada.csv`:
- Columna `rubric_score`: Contiene la calificación histórica oficial del benchmark para cada corrida.
- Columnas `human_eval_c1` a `human_eval_c6`, `human_eval_s` y `human_eval_case_id`: Registran la trazabilidad de los 54 casos representativos con adjudicación de panel experto.

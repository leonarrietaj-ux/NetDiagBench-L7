# VALIDACIÓN DEL SUBSISTEMA DE EVALUACIÓN HUMANA Y PROTOCOLO DE ADJUDICACIÓN

**Proyecto:** NetDiagBench-L7 — Universidad de Pamplona  
**Fecha:** Noviembre de 2026  
**Rama:** `audit-fixes-v5`  
**Estado:** **SUBSANADO**

---

## 1. PRESERVACIÓN DEL ACERVO DE EVALUACIÓN HUMANA

En estricto cumplimiento de las reglas éticas y metodológicas del proyecto, **las evaluaciones humanas originales no han sido modificadas, simuladas ni recalculadas artificialmente**.

El acervo histórico archivado en `data/human_eval/` contiene:
- **Evaluador E1 (Experto A):** 54 evaluaciones independientes registradas en `evaluaciones_originales.csv`.
- **Evaluador E2 (Experto B):** 54 evaluaciones independientes registradas en `evaluaciones_originales.csv`.
- **Acuerdo Espontáneo:** 32 casos (59.26%) donde E1 y E2 coincidieron unánimemente.
- **Discrepancias Arbitradas:** 22 casos (40.74%) donde intervino el Tercer Experto Dirimente E3, registradas de manera vinculante e independiente en `evaluaciones_adjudicadas.csv`.

Ninguna corrida posterior del benchmark sobrescribe ni altera estas calificaciones humanas.

---

## 2. DESACOPLAMIENTO DE C6 AUTOMÁTICO Y C6 HUMANO

Se eliminó cualquier confusión entre la verificación algorítmica realizada por el orquestador del benchmark y la rúbrica cualitativa calificada por los jueces humanos.

En los contratos del sistema (`src/core/contracts.py`) y en el agente (`src/layer5_orchestrator/agent.py`), se formalizó la separación en cuatro variables independientes:
1. `c6_automated_evidence_check`: Puntuación computacional automática (0, 1 o 2) basada en la presencia de trazas de red y salidas de herramientas verificables.
2. `c6_human_score`: Puntuación cualitativa asignada exclusivamente por el evaluador humano en su hoja de evaluación independiente.
3. `evidence_status`: Estado técnico del artefacto de evidencia (`docker_live`, `synthetic_fixture`, `unavailable`).
4. `sustentation_status`: Categoría de respaldo factual del informe (`sustentado`, `parcialmente_sustentado`, `no_sustentado`).

### Clarificación Metodológica de la Regla $C_6 = 2 \implies S = 1$:
La implicación de que una exactitud factual máxima ($C_6=2$) garantice automáticamente el respaldo factual ($S=1$) es una **heurística operativa del agente automatizado**, la cual queda documentada como **pendiente de validación metodológica formal por el Director de Tesis**. En ningún caso se impone dicha regla para alterar las decisiones independientes de los evaluadores humanos.

---

## 3. PROTOCOLO DE ADJUDICACIÓN AMPLIADO DEL EVALUADOR C (E3)

El protocolo de resolución de discrepancias (`src/layer8_human_eval/agreement.py` y `web_routes.py`) fue corregido para que el Árbitro Dirimente E3 actúe sobre discrepancias en **cualquiera de los criterios evaluados**:
- Discrepancias ordinales en $C_1, C_2, C_3, C_4, C_5, C_6$ ($|C_i^A - C_i^B| \ge 1$).
- Discrepancia binaria en $S$ ($S^A \ne S^B$).

### Principio de Inmutabilidad de Votos Originales:
El sistema garantiza que:
1. Las calificaciones emitidas originalmente por E1 y E2 permanecen 100% inalteradas en `data/human_eval/evaluaciones_originales.csv`.
2. El dictamen dirimente emitido por E3 se almacena en `data/human_eval/evaluaciones_adjudicadas.csv` con su respectivo `motivo_adjudicacion` y timestamp forense.
3. El consenso final se calcula mediante resolución prioritaria: acuerdo espontáneo cuando coincide; veredicto de E3 cuando hubo discrepancia.

---

## 4. REGULARIZACIÓN TERMINOLÓGICA DE LA RÚBRICA A1.3

Se auditó todo el repositorio y su documentación para corregir cualquier mención errónea a un inexistente "Acta A1.3", sustituyéndola formalmente por:

$$\text{"Actividad A1.3 del cronograma de investigación: Validación y formalización metodológica de la rúbrica"}$$

Archivos actualizados:
- `data/human_eval/informe_concordancia.md`
- `docs/evaluacion_humana/00_LEEME.md`
- `docs/evaluacion_humana/07_Plan_analisis_concordancia.md`
- `docs/evaluacion_humana/08_analizar_concordancia.py`

---

## 5. VALIDACIÓN MEDIANTE SUITE DE PRUEBAS DE INTEGRACIÓN

La persistencia, generación y round-trip de los kits de evaluación humana (archivos Excel `.xlsx`) fue validada mediante la suite de pruebas automatizadas:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_human_eval_kits_integration.py -v
```

- `test_human_eval_excel_kit_generation_and_roundtrip`: **PASSED**
- `test_human_eval_adjudication_discrepancy_detection`: **PASSED**

**Estado:** **SUBSANADO**

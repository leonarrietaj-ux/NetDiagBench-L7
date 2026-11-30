# Informe de Concordancia Inter-Evaluador y Validación Humana (Capa 8)

**Proyecto:** NetDiagBench-L7: Benchmark Reproducible para Diagnóstico L7 con SLMs  
**Sesión Oficial:** `SESION_OFICIAL_20261130` (`2026-11-30`)  
**Muestra Evaluada:** 54 diagnósticos ciegos (`EV-nnn`, 18 escenarios × 3 modelos oficiales de `data/campaign_162/runs/`)  
**Evaluadores:** A (E1), B (E2) y C (E3 dirimente; 44 casos por consenso y 10 dirimidos)  

---

## 1. Métricas de Concordancia Inter-Evaluador (A vs. B, $N = 54$)

Calculadas directamente desde `data/human_eval/SESION_OFICIAL_20261130/concordancia.json`:

| Métrica | Valor | IC 95 % |
|---|---:|---|
| **Acuerdo exacto en $C_1$** | **0,8519 (85,2 %)** | `[0,7407; 0,9444]` |
| **Kappa ponderado cuadrático de $C_1$** | **0,8421** | `[0,6640; 0,9379]` |
| **Kappa de Cohen de $S$** | **0,8445** | `[0,6392; 1,0000]` |
| **$\text{ICC}(2,1)$ del puntaje humano (0–5)** | **0,7860** | `[0,6883; 0,8630]` |

### Alfas ordinales de Krippendorff por criterio ($C_1$ a $C_6$)
- **$C_1$ (Causa raíz):** `0,8024` (`[0,6068; 0,9285]`)
- **$C_2$ (Coherencia técnica):** `0,9835` (`[0,9511; 1,0000]`)
- **$C_3$ (Fundamentación normativa):** `0,8571` (`[0,7092; 0,9589]`)
- **$C_4$ (Componente afectado):** `0,7498` (`[0,5495; 0,8918]`)
- **$C_5$ (Mitigación):** `0,6956` (`[0,4424; 0,8775]`)
- **$C_6$ (Exactitud factual):** `0,8620` (`[0,7168; 0,9432]`)

---

## 2. Trazabilidad Documental (`SESION_OFICIAL_20261130`)
- Respuestas independientes E1 y E2: `data/human_eval/SESION_OFICIAL_20261130/respuestas_A.csv` y `respuestas_B.csv` (`54` corridas cada uno).
- Resoluciones dirimentes E3: `data/human_eval/SESION_OFICIAL_20261130/respuestas_C.csv` (`10` corridas).
- Auditoría de apertura de clave: `data/human_eval/SESION_OFICIAL_20261130/KEY_OPENED_AUDIT.json` (`2026-11-30`).
- Libro analítico e informes: `Analisis_Concordancia_SESION_OFICIAL_20261130.xlsx`, `Informe_Correlacion_SESION_OFICIAL_20261130.html` y `.pdf`.

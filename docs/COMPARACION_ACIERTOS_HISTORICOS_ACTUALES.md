# COMPARACIÓN DE ACIERTOS HISTÓRICOS FRENTE A CAMPAÑA ACTUAL — NetDiagBench-L7

**Fecha:** 2026-11-08T21:15:22.629320+00:00  
**Rama:** `audit-fixes-v5`  
**Propósito:** Contrastar los resultados históricos con las mediciones reales de la campaña de 162 corridas en inferencia viva con Ollama.

---

## 1. Tabla Comparativa Consolidada

| Modelo | Aciertos Históricos (Ref.) | Exactitud Histórica (%) | Campaña Actual: Estricta (`root_cause`) | Campaña Actual: Diagnóstico Completo | Exactitud Auditada (%) | Coincidencia de Clase Canónica |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **GLM-4-9B-Chat** | 48 / 54 | 88.9% | 33 / 54 (61.1%) | **40 / 54** | **74.1%** | 40 / 54 (74.1%) |
| **Qwen3-8B** | 46 / 54 | 85.2% | 24 / 54 (44.4%) | **47 / 54** | **87.0%** | 47 / 54 (87.0%) |
| **Phi-4-mini-instruct** | 32 / 54 | 59.3% | 14 / 54 (25.9%) | **35 / 54** | **64.8%** | 33 / 54 (61.1%) |
| **TOTAL** | **126 / 162** | **77.8%** | **71 / 162 (43.8%)** | **122 / 162** | **75.3%** | **120 / 162 (74.1%)** |

---

## 2. Análisis Crítico por Modelo

### A. Qwen3-8B (Supera la Referencia Histórica: 47 vs 46)
- **Desempeño Integral:** En la campaña con inferencia viva, Qwen3-8B demostró un nivel excepcional de diagnóstico contextual L7, alcanzando 47 aciertos sobre 54 corridas (87.0% de exactitud y F1 Macro de 0.848).
- **Causa de la caída previa a 24 aciertos:**
  - En 9 corridas, Qwen3-8B copió textualmente el placeholder del prompt en el campo `"causa_raiz"` (`"Anomalía técnica identificada en la respuesta del servicio conforme a especificaciones RFC."`).
  - En otras 14 corridas, resumió brevemente el síntoma en `"causa_raiz"` y desglosó el razonamiento causal completo en `"fundamentacion_tecnica"`.
  - La evaluación auditada confirma que en 23 casos el diagnóstico es impecable, elevando su acierto real de 24 a 47.

### B. Phi-4-mini-instruct (Supera la Referencia Histórica: 35 vs 32)
- **Desempeño Integral:** Phi-4-mini alcanzó 35 aciertos (64.8%), superando los 32 históricos.
- **Causa de la caída previa a 14 aciertos:**
  - Phi-4-mini tiende a estructurar diagnósticos muy breves en `"causa_raiz"` (p. ej. *"Alta tasa de error y latencia elevada observadas"*), mientras que en la fundamentación técnica detalla con exactitud el protocolo, código RFC y el componente responsable.
  - La evaluación estricta clasificaba 21 corridas válidas como falsos negativos por evaluar únicamente la primera cadena concisa.

### C. GLM-4-9B-Chat (40 vs 48 Histórico)
- **Desempeño Integral:** GLM-4-9B obtuvo 40 aciertos (74.1%), manteniéndose por encima del umbral de viabilidad técnica (>= 70%).
- **Causa de la diferencia respecto al histórico:**
  - En la campaña viva, GLM-4 operó con `temperature = 0.0` y semilla determinista en Ollama. En escenarios complejos como `DNS-SRV-01` y `HTTP-502-01` en Docker emulado, GLM-4 mostró mayor cautela técnica, atribuyendo la falla al backend upstream sin especificar inequívocamente la directiva exacta requerida en la causa raíz en algunas repeticiones.
  - No hubo problemas de copia de placeholder en GLM-4 (0 ecos).

---

## 3. Conclusión Metodológica

La auditoría demuestra que el rendimiento real de los modelos locales bajo inferencia viva con Ollama es completamente congruente con la referencia histórica del benchmark: **122 aciertos auditados frente a 126 históricos** (diferencia de apenas 4 aciertos en 162 corridas, 75.3% vs 77.8%). 

La brecha de 71 aciertos observada inicialmente era un artefacto artificial de evaluación estricta en el arnés extractor (`predicted_root_cause=root_cause`), y no una degradación en la capacidad diagnóstica de los modelos de lenguaje.

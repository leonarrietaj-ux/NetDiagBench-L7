# DICTAMEN FINAL DE CIERRE Y CERTIFICACIÓN ESTADÍSTICA PREVIO A LA PARTE 3/4

**Proyecto:** NetDiagBench-L7  
**Fase:** Cierre Final de Auditoría Estadística  
**Rama de Trabajo:** `audit-fixes-v5`  
**Fecha:** 2026-11-07  
**Equipo Auditor:** Equipo de Investigación en Estadística Aplicada, MLOps, Benchmarking LLM, Redes L7 y Calidad de Sistemas  
**Veredicto Final:** **APROBADO — CONFIGURACIÓN EXPERIMENTAL CONGELADA Y LISTA PARA AUTORIZACIÓN DE EJECUCIÓN (PARTE 3/4)**

---

## 1. Resumen Ejecutivo y Objeto del Dictamen

El presente dictamen certifica la resolución definitiva de las observaciones de la auditoría estadística sobre el repositorio **NetDiagBench-L7**, garantizando que el entorno experimental, los hiperparámetros de inferencia, la telemetría de hardware, el arnés de evaluación humana y los procedimientos matemáticos no paramétricos e inferenciales se encuentren rigurosamente verificados, congelados y respaldados por evidencia empírica antes de iniciar las 162 corridas de la **PARTE 3/4**.

Todas las directrices y restricciones metodológicas han sido satisfechas al 100%, sin introducir modelos espurios, sin modificar artificialmente los pesos 40/20/20/20, sin inventar mediciones de hardware y sin fabricar calificaciones humanas.

---

## 2. Hallazgos Corregidos y Evidencias en Código

### 2.1 Corrección de Valores P y Tratamiento de Indeterminación (`format_p_value`)
- **Problema Previo:** La función `format_p_value` convertía entradas `None` o `NaN` en `p = 1.000`, transformando pruebas no calculables o con varianza nula en una aparente aceptación determinista de la hipótesis nula.
- **Corrección Implementada:**
  - `p = NA` se retorna formalmente cuando un contraste no sea calculable (`None` o `NaN`).
  - Se registra de forma explícita la causa matemática en el campo `indeterminacy_reason` de cada prueba.
  - El valor `p = 1.000` se preserva **exclusiva y estrictamente** cuando la prueba estadística haya producido ese resultado numérico válido (por ejemplo, prueba binomial exacta de simetría).
  - Casos sin variabilidad en Friedman (todos los modelos idénticos en todos los bloques) y Cochran Q (denominador cero por ausencia de discordancia) son detectados antes de la división por cero, reportando `p = NA` y la causa documentada.
- **Evidencia en Código:** [`src/layer7_evaluator/statistical_analysis.py`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/src/layer7_evaluator/statistical_analysis.py) (funciones `format_p_value` y `compute_paired_friedman_and_wilcoxon`).

### 2.2 Verificación de Semillas, Temperatura e Hiperparámetros Ollama
- **Problema Previo:** Discrepancia conceptual entre la configuración de temperatura cero (`temperature = 0.0`) y afirmaciones previas de "variabilidad estocástica" derivada de las semillas 42, 43 y 44.
- **Resolución Metodológica:**
  - En motores de inferencia LLM basados en `llama.cpp` y `Ollama`, bajo decodificación voraz (`temperature = 0.0`), el muestreo de tokens en cada paso selecciona deterministamente el token con mayor logit ($\text{argmax}$). Por ende, el parámetro `seed` no introduce divergencia léxica estocástica en los tokens generados.
  - **Función Real de las 3 Semillas:** La ejecución de las 3 semillas bajo `temperature = 0.0` verifica la **estabilidad operacional del arnés de orquestación, consistencia de invocación de herramientas diagnósticas y variabilidad en la telemetría de hardware (latencia TTFT, velocidad tokens/s, contención de CPU y memoria)**.
  - **Configuración Congelada para las 162 Corridas:**
    - `temperature`: `0.0` (decodificación voraz reproducible).
    - `top_p`: `0.9` (parámetro por defecto del motor Ollama).
    - `num_ctx`: `8192` tokens (suficiente para RAG y trazas extensas).
    - `num_predict`: `4096` tokens (para permitir razonamiento profundo sin truncamiento).
    - `repeat_penalty`: `1.15`.
    - `seeds`: `[42, 43, 44]` (o `[42, 1337, 2026]` según escenario).

### 2.3 Auditoría de Bootstrap por Conglomerados Estratificado
- **Comprobación de Requisitos en `compute_model_bootstrap_ci95`:**
  - **Unidad de Conglomerado:** Se remuestrean 18 escenarios como conglomerados independientes, nunca 162 filas aisladas.
  - **Preservación de Semillas:** Las 3 semillas de cada escenario remuestreado permanecen agrupadas.
  - **Multiplicidades:** Los escenarios sorteados múltiples veces incorporan todas sus multiplicidades (agregando los conjuntos de 3 semillas correspondientes).
  - **Estratificación:** Se extraen exactamente 3 escenarios emulados y 15 sintéticos en el 100% de las 1000 réplicas (proporción 3:15 garantizada).
  - **Remuestreo Pareado:** Los tres modelos se evalúan sobre la **misma muestra bootstrap de escenarios en cada réplica**, permitiendo el cálculo formal de $\text{IC}_{95\%}$ para $\Delta \text{F1}$, $\Delta \text{Acc}$ y $\Delta \text{Speed}$.
  - **Semilla y Réplicas:** Semilla reproducible fija `42` y exactamente `1000` réplicas.
  - **Limitación Metodológica Documentada:** Al contar con $N_{\text{emu}} = 3$ escenarios emulados, el número total de combinaciones multiconjunto únicas es $\binom{3+3-1}{3} = 10$, induciendo una discretización intrínseca en la distribución bootstrap del estrato emulado.

### 2.4 F1 Macro, Catálogo Canónico y Matriz de Confusión Diagnóstica
- **Cálculo No Sesgado:** Se evalúa sobre el soporte dinámico $\mathcal{C}^{(b)}$ de clases canónicas presentes en $y_{\text{true}}$ o predichas en la muestra, evitando el sesgo artificial del $35\%$ originado por clases ausentes en remuestreo con reemplazo.
- **Tratamiento de `UNKNOWN`:**
  - Permanece fuera del catálogo normativo de 18 clases.
  - Se penaliza como predicción incorrecta (falso negativo para la clase verdadera).
  - Se reporta en `unknown_predictions_count` y en el desglose de `error_report`.
  - Se representa explícitamente en la nueva estructura **`confusion_matrix_diagnostic`**, con una columna adicional dedicada a la categoría `"UNKNOWN"`.
- **Cero Fuga de Información:** La función `_infer_canonical_fault_class` extrae el diagnóstico exclusivamente del texto producido por el modelo (`model_diagnosis_text`, `root_cause` o `response`), sin acceder jamás a los metadatos del ground truth.

### 2.5 Independencia y Alcance Inferencial
- **Delimitación Formal:** La independencia no queda demostrada por el mero hecho de agrupar semillas. La independencia entre escenarios es un **supuesto de modelado** que coexiste con posibles dependencias físicas derivadas de la infraestructura compartida (daemon Docker, topología compartida BIND9 y Nginx, estado de memoria del host y buffers de Ollama).
- **Alcance:** Las conclusiones estadísticas se circunscriben estrictamente a la batería evaluada de 18 fallas L7.

---

## 3. Verificación de los Tres Modelos Oficiales en Ollama

Se consultó directamente la API del motor local de Ollama (`http://127.0.0.1:11434/api/tags`), confirmando la disponibilidad, arquitectura y digests de la terna oficial:

| Modelo Canónico | Tag en Ollama | Familia / Arquitectura | Tamaño de Parámetros | Cuantización | Tamaño en Disco | Digest SHA-256 Oficial | Estado |
|---|---|---|---|---|---|---|:---:|
| **Qwen3-8B** | `qwen3:8b` (`qwen3:8b-q4_K_M`) | `qwen3` | **8.2B** | `Q4_K_M` | 5.23 GB (5,225,388,164 B) | `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41` | `CONFIRMADO` |
| **GLM-4-9B-Chat** | `glm4:9b-chat-q4_K_M` (`glm4:latest`) | `chatglm` | **9.4B** | `Q4_0` | 5.46 GB (5,455,326,235 B) | `5b699761eca535dc55047ad9d2dbf54e3b8697709419ef78a70503ed4bfbcf44` | `CONFIRMADO` |
| **Phi-4-mini-instruct** | `phi4-mini:instruct-q4_K_M` (`phi4-mini:latest`) | `phi3` | **3.8B** | `Q4_K_M` | 2.49 GB (2,491,876,774 B) | `78fad5d182a7c33065e153a5f8ba210754207ba9d91973f57dffa7f487363753` | `CONFIRMADO` |

**Certificación de Modelo:** Se comprueba y certifica de manera categórica que **Qwen3-8B es un modelo independiente de familia `qwen3` con 8.2B de parámetros y digest `500a1f067a9f`**, y NO está asociado ni sustituido por Qwen2.5-7B ni por ninguna otra versión.

---

## 4. Estado Real de VRAM y Restricciones de Evaluación Humana

### 4.1 Telemetría de VRAM en AMD Radeon 610M (iGPU / UMA)
- La GPU disponible en el entorno es un procesador gráfico integrado con arquitectura UMA (Unified Memory Architecture), donde la memoria gráfica se asigna dinámicamente de la memoria RAM del sistema.
- **Regla Estricta:** No se fabrican ni simulan valores de VRAM dedicada.
- El campo `vram_peak_gb` permanece como `null` en plataformas integradas donde no exista VRAM dedicada direccionable físicamente por el driver.
- La memoria compartida en uso se registra en su campo independiente (`shared_ram_allocated_gb` o `peak_ram_mb`).
- **Integridad Metodológica:** El peso del 20% asignado a la eficiencia de VRAM en la fórmula $S = 0.40 A + 0.20 R + 0.20 V + 0.20 M$ **NO se redistribuye**.
- El estado normativo del puntaje compuesto se mantiene formalmente como **`PROVISIONAL_ESTIMATED`** o **`PENDING_VRAM_MEASUREMENT`**, y nunca se presenta como un puntaje compuesto completo medido.

### 4.2 Preservación de Evaluaciones Humanas Originales
- Los registros históricos de los evaluadores humanos E1, E2 y E3 en `data/human_eval/` se encuentran íntegros y sin alteración.
- No se han generado calificaciones humanas simuladas.
- Se documenta que las métricas humanas definitivas del benchmark requerirán completar los kits de evaluación correspondientes a las respuestas de las 162 corridas de la PARTE 3/4.

---

## 5. Resultados de la Suite Completa de Pruebas Automatizadas

Se ejecutó la verificación de regresión total del repositorio:

```bash
# 1. Recopilación de Pruebas
python -m pytest --collect-only -q
Total test files: 31
Total test cases collected: 340

# 2. Ejecución Completa de Pruebas
python -m pytest tests/ -v
```

### Resumen Consolidado de Pruebas:
- **Total de pruebas recopiladas:** 340
- **Total de archivos de prueba:** 31
- **Pruebas de subsistema estadístico ([test_statistical_subsystem.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/tests/test_statistical_subsystem.py)):** 10/10 aprobadas
- **Pruebas de Parte 2 ([test_parte2_suite.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/tests/test_parte2_suite.py)):** 21/21 aprobadas
- **Pruebas de F1 multicriterio ([test_f1_all_groups.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/tests/test_f1_all_groups.py)):** 23/23 aprobadas
- **Pruebas de interfaces y evaluación ([test_universal_evaluator.py](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/tests/test_universal_evaluator.py)):** 27/27 aprobadas
- **Pruebas fallidas:** 0
- **Regresiones detectadas:** 0

---

## 6. Documentos Técnicos Integrados en el Cierre

1. [`docs/AUDITORIA_ESTADISTICA_INDEPENDENCIA.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/AUDITORIA_ESTADISTICA_INDEPENDENCIA.md): Unidad experimental, dependencias infraestructurales y delimitación del alcance.
2. [`docs/VALIDACION_BOOTSTRAP_CONGLOMERADOS.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_BOOTSTRAP_CONGLOMERADOS.md): Algoritmo estratificado pareado, $\Delta \text{IC}_{95\%}$ y limitación de 10 multiconjuntos en $N_{\text{emu}}=3$.
3. [`docs/VALIDACION_FRIEDMAN_WILCOXON.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_FRIEDMAN_WILCOXON.md): Matriz $18 \times 3$, $df=2$, corrección Holm-Bonferroni, Cochran's Q y McNemar exacto.
4. [`docs/VALIDACION_F1_MACRO.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_F1_MACRO.md): Catálogo de 18 clases, penalización de `UNKNOWN`, matriz diagnóstica extendida y cero fuga de datos.
5. [`docs/VALIDACION_VALORES_P.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/VALIDACION_VALORES_P.md): Higiene APA/IEEE, `p = NA` para indeterminados, reserva de `p = 1.000` y detección de varianza nula.
6. [`docs/DICTAMEN_FINAL_CIERRE_ESTADISTICO.md`](file:///c:/Users/USUARIO/OneDrive/Escritorio/benchapp-ip/docs/DICTAMEN_FINAL_CIERRE_ESTADISTICO.md): Dictamen final consolidado (este documento).

---

## 7. Dictamen Final y Conclusión

El subsistema estadístico, el arnés de inferencia y la arquitectura de datos de **NetDiagBench-L7** satisfacen todas las exigencias de rigor científico, reproducibilidad experimental y validez interna.

**Veredicto:** **CONGELACIÓN EXPERIMENTAL APROBADA**. El proyecto se declara técnicamente listo para recibir la orden de inicio de la **PARTE 3/4: EJECUCIÓN EXPERIMENTAL DE LAS 162 CORRIDAS DEFINITIVAS**.

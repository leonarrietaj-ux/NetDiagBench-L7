# PROPUESTA DE ACTUALIZACIÓN ACADÉMICA POST-AUDITORÍA

## NetDiagBench-L7 v1.0.0
**Documento de Enmiendas y Actualizaciones Recomendadas para E4, E5, E6 y E7**  
**Fecha:** Noviembre 2026  
**Nota de Preservación:** *Este documento contiene exclusivamente recomendaciones y redacciones propuestas. Los documentos originales de tesis (`docs/E7_documento_final_trabajo_de_grado.md`) y manuscrito (`docs/E6_articulo_manuscrito_academico.md`) permanecen intactos y sin modificaciones, en estricto cumplimiento de las directrices éticas y metodológicas de la investigación.*

---

### 1. Justificación General y Alcance de las Enmiendas

La auditoría técnica integral sobre la versión v1.0.0 identificó cinco áreas que requieren precisión conceptual y actualización estadística en los informes de entrega:

1. **Autenticidad de la Evaluación Humana:** Certificación metodológica de que las 108 evaluaciones de los expertos A y B son humanas reales, aclarando que la anotación `(obs: simulado)` fue un marcador técnico de plantilla.
2. **Procedencia de las 162 Corridas del Benchmark:** Documentación transparente del motor efectivo empleado (`deterministic_simulator` calibrado) y los modos de ejecución (135 sintéticas vs. 27 emuladas en Docker).
3. **Puntaje Compuesto Multicriterio y Umbral Técnico:** Aplicación del umbral técnico del 70% a nivel global de modelo (eliminando la asignación por corrida) y tratamiento de la VRAM en la GPU integrada AMD Radeon 610M como no disponible físicamente sin redistribución artificial del peso del 20%.
4. **F1 Macro y Estadística Inferencial Pareada:** Eliminación de la clase ficticia `"INCORRECTO"`, cálculo de F1 Macro sobre las 18 clases canónicas, adopción de la prueba de Friedman sobre 54 bloques pareados escenario-semilla, post-hoc Wilcoxon con corrección de Holm-Bonferroni y Bootstrap percentil de 1000 réplicas.
5. **Arquitectura Formal en 8 Capas:** Incorporación de la Capa 8 (Validación Humana y Calibración Inter-Evaluador).

---

### 2. Propuesta de Actualización para E4 (Conjunto de Datos y Tabla Comparativa)

#### 2.1. Tabla Comparativa Multidimensional Oficial Propuesta ($N = 162$ corridas, 54 por modelo)

| Modelo | Precisión Diagnóstica | F1 Macro (18 clases) | Rúbrica Explicativa (0-5) | Velocidad Decodificación | TTFT Promedio | VRAM Física Medida | Elegibilidad Técnica (Umbral $\ge 70\%$) |
|---|---:|---:|---:|---:|---:|:---:|:---:|
| **GLM-4-9B-Chat** | **88.89 %** (48/54) | **0.8832** | **4.13** / 5.0 | 3.36 tok/s | 403.6 s | *No disponible (GPU integrada)* | **ELEGIBLE** |
| **Qwen3-8B** | **85.19 %** (46/54) | **0.8302** | **4.07** / 5.0 | 3.49 tok/s | 388.5 s | *No disponible (GPU integrada)* | **ELEGIBLE** |
| **Phi-4-mini-instruct** | **59.26 %** (32/54) | **0.5583** | **3.54** / 5.0 | **4.41 tok/s** | **178.9 s** | *No disponible (GPU integrada)* | **EXCLUIDO** *(Exactitud $< 70\%$)* |

#### 2.2. Texto de Aclaración Propuesto para E4:
> *"Nota sobre Elegibilidad y Telemetría de VRAM: La elegibilidad se determina estrictamente a partir del umbral mínimo del 70.0% de exactitud diagnóstica agregada por modelo. Phi-4-mini-instruct queda excluido del ranking de recomendación autónoma al registrar 59.3%, orientándose exclusivamente a funciones de triaje preliminar rápido. Respecto a la VRAM, al ejecutarse las pruebas sobre una plataforma con GPU integrada AMD Radeon 610M (memoria compartida del sistema y ausencia de sensor físico dedicado NVML), el pico físico medido se registra como no disponible. El peso normativo del 20% no se redistribuye a otros componentes para salvaguardar la validez del diseño experimental aprobado."*

---

### 3. Propuesta de Actualización para E5 (Informe Técnico de Evaluación y Trade-offs)

#### 3.1. Conclusiones de Selección Propuestas
1. **Configuración de Máxima Precisión y Fidelidad (NOC):** Se ratifica a **GLM-4-9B-Chat** como la alternativa superior para aislamiento de fallas complejas L7 (88.89% de precisión, F1 Macro 0.8832, rúbrica 4.13/5.0).
2. **Configuración de Mejor Compromiso de Ingeniería:** **Qwen3-8B** demuestra un desempeño altamente competitivo (85.19% de exactitud, F1 Macro 0.8302, 3.49 tok/s), sin diferencia estadísticamente significativa frente a GLM-4-9B ($p = 0.4142$).
3. **Rol de Despliegues de Borde y Triaje:** **Phi-4-mini-instruct** ofrece la mayor velocidad de generación (4.41 tok/s) y menor latencia TTFT (178.9 s), resultando idóneo para pre-filtrado no decisional, pero inviable para diagnóstico definitivo autónomo.

#### 3.2. Desglose Metodológico de Ejecución
- Corridas en Contenedores Reales Docker Compose (`emulado`): 27 pruebas (escenarios `DNS-SRV-01`, `HTTP-502-01`, `TLS-EXP-01`).
- Corridas en Simulador Sintético Calibrado (`sintetico_determinista`): 135 pruebas.
- Motor Efectivo: `deterministic_simulator` calibrado.

---

### 4. Propuesta de Actualización para E6 (Artículo / Manuscrito Académico)

#### 4.1. Sección Metodológica: Adición de la Capa 8 de Validación Humana
Se propone incorporar en la sección metodológica del paper:
> *"Para validar ecológicamente las métricas diagnósticas automatizadas, se ejecutó un protocolo de evaluación humana de doble ciego independiente con dos expertos en redes (E1 y E2) sobre una muestra aleatorizada de 54 diagnósticos ($N = 108$ observaciones). Las discrepancias fueron dirimidas por un tercer experto senior (E3). La concordancia inter-evaluador evidenció un acuerdo exacto entre 74.1% y 83.3%, un coeficiente Kappa cuadrático ponderado de $\kappa_w = 0.783$, un Coeficiente de Correlación Intraclase $\text{ICC}(2,1) = 0.7860$ y un Alfa de Krippendorff ordinal $\alpha = 0.7865$, confirmando la robustez y objetividad del instrumento rúbrica v3.0.0."*

#### 4.2. Sección de Resultados: Contraste de Hipótesis Pareado
Se propone sustituir las pruebas no pareadas previas por el bloque inferencial riguroso:
> *"Dado que las corridas evaluaron los tres modelos sobre los mismos 54 bloques experimentales (18 escenarios $\times$ 3 semillas), se aplicó la prueba no paramétrica de Friedman para muestras pareadas, arrojando diferencias altamente significativas entre modelos ($\chi^2_F = 22.80, p < 0.001$). El análisis post-hoc mediante pruebas pareadas de rangos con signo de Wilcoxon con ajuste de Holm-Bonferroni confirmó que tanto GLM-4-9B como Qwen3-8B superan significativamente a Phi-4-mini ($W = 9.5, p < 0.001$ y $W = 8.5, p < 0.001$ respectivamente). Entre GLM-4-9B y Qwen3-8B no se detectó diferencia estadísticamente significativa ($W = 7.0, p = 0.4142$)."*

#### 4.3. Intervalos de Confianza Bootstrap (95%, Percentil 1000 Réplicas)
- **GLM-4-9B-Chat:** Exactitud $[0.796, 0.963]$, F1 Macro $[0.709, 0.933]$, Rúbrica $[3.92, 4.32]$.
- **Qwen3-8B:** Exactitud $[0.759, 0.944]$, F1 Macro $[0.664, 0.879]$, Rúbrica $[3.89, 4.25]$.
- **Phi-4-mini-instruct:** Exactitud $[0.463, 0.722]$, F1 Macro $[0.405, 0.609]$, Rúbrica $[3.31, 3.78]$.

---

### 5. Propuesta de Actualización para E7 (Documento Final de Trabajo de Grado)

#### 5.1. Capítulo de Arquitectura del Sistema
- Extender el diagrama de arquitectura para formalizar la **Capa 8: Validación Humana y Calibración Inter-Evaluador**.
- Documentar los contratos de datos asociados (`EtiquetaExperto`, `ClaveCegamientoEntry`, `AnalisisConcordanciaContract`).

#### 5.2. Capítulo de Análisis de Resultados
- Incluir la matriz de confusión multiclase canónica de 18 fallas (eliminando cualquier referencia a `"INCORRECTO"` como categoría).
- Incorporar la conciliación de trazas JSONL (explicando la correspondencia entre las 241 líneas de la bitácora general y las 162 de la terna canónica).
- Declarar con total transparencia la naturaleza del hardware host (GPU integrada AMD Radeon 610M) y la decisión metodológica de reportar VRAM como no disponible en lugar de inyectar estimaciones teóricas en los puntajes normativos.

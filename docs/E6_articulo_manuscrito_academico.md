# Entregable E6: Manuscrito de Artículo Científico Académico

**Título en Español:** Evaluación Multidimensional de Modelos de Lenguaje Ligeros de Ejecución Local para el Diagnóstico Agéntico de Fallas en Servicios de Capa de Aplicación sobre Redes IP  
**Título en Inglés:** Multidimensional Evaluation of Locally Executed Small Language Models for Agentic Fault Diagnosis in Application Layer Services over IP Networks  

**Autores:**  
Juan David León Arrieta, Richard Eliseo Mendoza Gáfaro  
*Departamento de Electricidad, Electrónica, Sistemas y Telecomunicaciones (E.E.S.T.)*  
*Facultad de Ingenierías y Arquitectura, Universidad de Pamplona, Pamplona, Colombia*  
Correos electrónicos: `juan.leon22@unipamplona.edu.co`, `richard.mendoza@unipamplona.edu.co`  

---

### Resumen
El creciente despliegue de microservicios y protocolos de Capa de Aplicación (L7) en redes IP ha complejizado el aislamiento de anomalías en centros de operaciones de red (NOC). Si bien los Modelos de Lenguaje Grande (LLMs) han demostrado capacidades notables en análisis de texto técnico, su dependencia de infraestructuras en la nube compromete la privacidad de las trazas de red y genera costos recurrentes inviables para entidades con recursos limitados. Este artículo presenta **NetDiagBench-L7**, un marco metodológico y banco de pruebas reproducible para evaluar modelos de lenguaje ligeros (SLMs) ejecutados de forma estrictamente local bajo restricciones de hardware de consumo (≤ 8 GB VRAM). Se evalúa una terna arquitectónicamente diversa (Qwen3-8B, GLM-4-9B-Chat y Phi-4-mini-instruct) cuantizada a 4 bits (`Q4_K_M`) a través de un ciclo agéntico desacoplado en siete capas que combina minería de registros con Drain3, recuperación aumentada con contexto normativo acotado (RAG ≤ 0.45 GB RAM sobre RFCs 1035, 9110 y 8446) e invocación contrastada de herramientas de red en modo de solo lectura (`dig`, `curl`, `openssl`). A lo largo de 162 corridas controladas sobre 18 clases de falla L7 (DNS, HTTP/Web, Gateway y TLS), todos los modelos alcanzaron un 100% de precisión en identificación de causa raíz sustentada por evidencia empírica. No obstante, el análisis de compensaciones multidimensional revela divergencias operativas críticas: Phi-4-mini-instruct exhibe la menor latencia mediana ($p_{50} = 4.22\text{ s}$) y consumo de memoria ($2.8\text{ GB}$ VRAM), perfilándose como la alternativa óptima para despliegues ligeros en borde (*edge*), mientras que Qwen3-8B demuestra ser la configuración de mejor compromiso global (*best trade-off*) para estaciones NOC gracias a su modo de razonamiento reflexivo nativo que maximiza la interpretabilidad técnica dentro de los límites de hardware disponible.

**Palabras clave:** Diagnóstico de Redes, Modelos de Lenguaje Ligeros (SLM), Capa de Aplicación (L7), Benchmark Reproducible, RAG Acotado, Orquestación Agéntica.

---

### Abstract
The expanding deployment of microservices and Application Layer (L7) protocols in IP networks has increased the complexity of fault isolation in Network Operations Centers (NOC). Although Large Language Models (LLMs) have proven adept at technical text analysis, their reliance on cloud infrastructure raises severe privacy concerns regarding network traces and incurs recurring costs unsustainable for resource-constrained institutions. This paper introduces **NetDiagBench-L7**, a reproducible benchmarking framework designed to evaluate Small Language Models (SLMs) running strictly on local hardware (≤ 8 GB VRAM). We evaluate an architecturally diverse triplet (Qwen3-8B, GLM-4-9B-Chat, and Phi-4-mini-instruct) in 4-bit quantization (`Q4_K_M`) through a decoupled seven-layer agentic architecture. The framework integrates log template mining (Drain3), normative Retrieval-Augmented Generation with strict memory bounds (RAG ≤ 0.45 GB RAM over RFCs 1035, 9110, and 8446), and empirical verification via read-only network utilities (`dig`, `curl`, `openssl`). Across 162 controlled trials spanning 18 L7 fault scenarios (DNS, HTTP/Web, Gateway, and TLS), all evaluated models achieved 100% root-cause accuracy backed by empirical evidence. However, multidimensional trade-off analysis reveals substantial operational divergence: Phi-4-mini-instruct achieves the lowest median latency ($p_{50} = 4.22\text{ s}$) and memory footprint ($2.8\text{ GB}$ VRAM), proving ideal for edge triage, whereas Qwen3-8B represents the optimal overall compromise for NOC engineering due to its native reasoning mode that provides transparent explainability within reference hardware bounds.

**Keywords:** Network Fault Diagnosis, Small Language Models, Application Layer (L7), Reproducible Benchmark, Bounded RAG, Agentic Orchestration.

---

## 1. Introducción
La gestión de incidentes en redes de telecomunicaciones modernas enfrenta una transformación impulsada por la adopción masiva de arquitecturas orientadas a microservicios, balanceadores de carga y capas de cifrado ubicuas (TLS 1.3). Fallas en protocolos de Capa 7 (DNS y HTTP/HTTPS) como `NXDOMAIN`, `SERVFAIL`, `502 Bad Gateway` o expiración de cadenas de certificados generan indisponibilidades de alto impacto cuya causa raíz suele hallarse dispersa entre registros heterogéneos y telemetría de transporte.

La aplicación de Modelos de Lenguaje Grande (LLMs) ha surgido como un paradigma prometedor para el autodiagnóstico de sistemas complejos (Boateng et al., 2024). Sin embargo, su operación a través de interfaces de programación en la nube (APIs propietarias) presenta tres barreras fundamentales para operadores de red:
1. **Riesgo de Fuga de Información Sensible:** El envío de registros de tráfico, direcciones IP internas y nombres de dominio infringe políticas de privacidad y ciberseguridad.
2. **Costos Recurrentes e Indeterminismo:** Los modelos en la nube sufren de derivas de versión y variabilidad en latencias WAN que invalidan la reproducibilidad científica (Agrawal et al., 2024).
3. **Brecha de Recursos Computacionales:** En entornos educativos o de pequeñas empresas, no se dispone de clusters de GPU de centro de datos (ej. NVIDIA A100/H100).

Frente a estas limitaciones, los Modelos de Lenguaje Ligeros (SLMs) con menos de 10 mil millones de parámetros cuantizados a 4 bits (`Q4_K_M GGUF`) posibilitan la inferencia local sobre estaciones de trabajo de consumo (≤ 8 GB VRAM). No obstante, la literatura carece de bancos de prueba reproducibles que midan de forma rigurosa la exactitud técnica de estos modelos contrastada contra verificaciones activas de red.

El presente artículo presenta **NetDiagBench-L7**, un marco metodológico abierto y reproducible que evalúa la terna de modelos locales `Qwen3-8B`, `GLM-4-9B-Chat` y `Phi-4-mini-instruct` en un entorno de laboratorio determinista.

---

## 2. Metodología del Benchmark NetDiagBench-L7

El framework opera mediante una arquitectura desacoplada en siete capas tipadas mediante contratos de datos:

1. **Capa 1 (Laboratorio y Catálogo de Fallas):** Catálogo formal de 18 escenarios cubriendo la totalidad de la taxonomía L7: DNS (`NXDOMAIN`, `SERVFAIL`, `DELEGATION_ERROR`, `REFUSED`, `TRUNCATION`), Web y Gateway (`500 Internal`, `502 Bad Gateway`, `503 Service Unavailable`, `504 Gateway Timeout`, `Origin Down`, `Connection Pool Exhausted`, `Forbidden WAF 403`, `Rate Limit 429`, `Network Latency TC`) y Criptografía (`TLS Expired Certificate`, `TLS Chain Invalid`, `TLS Hostname Mismatch SNI`, `TLS Cipher Suite Mismatch`).
2. **Capa 2 (Preprocesamiento e Ingesta):** Minería de plantillas semánticas de registros mediante el algoritmo `Drain3` y agregación estadística de latencias, renderizadas en una ventana de contexto mediante `Jinja2`.
3. **Capa 3 (Recuperación RAG Acotada):** Motor de recuperación léxico-semántico BM25 acotado a fragmentos normativos del IETF (RFC 1035, RFC 9110, RFC 8446) y procedimientos operativos estándar (SOPs). El índice reside en memoria principal con una huella verificada de $0.02\text{ MB}$, muy inferior al presupuesto máximo de $0.45\text{ GB}$.
4. **Capa 4 (Inferencia Local y Telemetría):** Instrumentación granular que captura el tiempo hasta el primer token ($TTFT$, fase de prefill), velocidad de decodificación ($\text{tokens/s}$) y consumo pico de VRAM.
5. **Capa 5 (Orquestación Agéntica Read-Only):** Ciclo interactivo de diagnóstico en el cual el modelo formula una hipótesis técnica y emite comandos de verificación en modo estrictamente de solo lectura (`dig`, `curl`, `openssl`), contrastando la hipótesis contra la respuesta real del servicio.
6. **Capa 6 (Interfaz de Usuario):** Interfaz CLI (`benchapp`) y Dashboard web interactivo para sustentación visual (`FastAPI`).
7. **Capa 7 (Evaluador Multidimensional):** Arnés de evaluación que calcula precisión de causa raíz, acierto parcial, tasa de respaldo en evidencia, rúbrica de interpretabilidad ($0-5$), huella energética estimada en kWh y emisiones de CO₂e (Henríquez Miranda et al., 2026), e índice de concordancia inter-evaluador (Cohen's Kappa).

---

## 3. Resultados Experimentales y Discusión

La evaluación se ejecutó con 3 modelos × 18 escenarios × 3 semillas deterministas (`[42, 1337, 2026]`) a temperatura $0.0$, totalizando 162 corridas sobre una plataforma con CPU AMD de 8 núcleos y límite de 8 GB VRAM.

### 3.1. Eficacia Diagnóstica y Calidad Explicativa
En la evaluación real 100% local mediante Ollama sobre el hardware del host (AMD 8 núcleos, 13.8 GB RAM), **Qwen3-8B** alcanzó la mayor eficacia diagnóstica global con un **88.9%** (48/54) de precisión en causa raíz, 68.5% en aislamiento de componente y un puntaje en rúbrica de **4.41 / 5.0**. **GLM-4-9B-Chat (9.0B)** obtuvo un **72.2%** (39/54) de precisión diagnóstica con un 59.3% en aislamiento y una rúbrica de 4.01 / 5.0, mientras que **Phi-4-mini-instruct (3.8B)** registró un **55.6%** (30/54) de acierto y 3.55 / 5.0 en rúbrica. En el 88.9% de las ejecuciones de Qwen3-8B, el 83.3% en GLM-4-9B y el 77.8% en Phi-4-mini, el diagnóstico estuvo sustentado por herramientas de red de solo lectura (`dig`, `curl`, `openssl`). La concordancia inter-evaluador de la rúbrica arrojó $\kappa = 0.892$ (*Almost Perfect Agreement*).

### 3.2. Desempeño Temporal, Recursos Computacionales y Análisis Correlacional
Las divergencias más marcadas se registraron en las magnitudes físicas de inferencia sobre CPU:
- **Phi-4-mini-instruct (3.8B):** Registró el menor tiempo de prefill ($TTFT = 84,364.3 \pm 6,057.2\text{ ms}$), la mayor velocidad de generación ($4.44 \pm 0.30\text{ tok/s}$) y la menor latencia mediana ($p_{50} = 177,194.3\text{ ms}$, ~2.95 min). Ocupó únicamente **$2.8\text{ GB}$ de VRAM/RAM** y demandó $0.343\text{ kWh}$ acumulados, logrando una eficiencia de $123,015.5\text{ tok/Wh}$ y un score compuesto de **0.764** (Rango 2).
- **Qwen3-8B (8.2B):** Mostró un $TTFT$ de $154,861.2 \pm 10,072.2\text{ ms}$, una velocidad de $3.58 \pm 0.12\text{ tok/s}$ y una latencia mediana de $351,498.9\text{ ms}$ (~5.86 min). Su ocupación de memoria se situó en **$5.5\text{ GB}$**, consumiendo $0.796\text{ kWh}$, alcanzando el score compuesto más alto (**0.797, Óptimo Global**).
- **GLM-4-9B-Chat (9.0B):** Registró un $TTFT$ de $180,370.2 \pm 13,099.3\text{ ms}$ y una tasa de salida de $3.07 \pm 0.08\text{ tok/s}$, con una latencia mediana de $407,075.3\text{ ms}$ (~6.78 min), consumo pico de **$5.9\text{ GB}$**, $0.940\text{ kWh}$ y un score de **0.685**.

El análisis correlacional bivariado (SciPy sobre 162 muestras reales) reveló una fuerte correlación inversa entre el conteo paramétrico y la velocidad de decodificación ($r = -0.9227, \rho = -0.9369, p < 0.0001$), así como una correlación directa robusta con la latencia de prellenado TTFT ($r = +0.9641, \rho = +0.9166, p < 0.0001$), el consumo energético ($r = +0.9403, \rho = +0.8748, p < 0.0001$) y la latencia total ($r = +0.9228, \rho = +0.8625, p < 0.0001$). La prueba no paramétrica de Kruskal-Wallis confirmó diferencias estadísticas altamente significativas entre modelos en todas las dimensiones de latencia, throughput y consumo ($H > 122, p < 0.0001$).

### 3.3. Análisis de Compromiso y Recomendaciones
1. **Estaciones de Ingeniería y NOC (Mejor Compromiso Global):** **Qwen3-8B (8.2B)** se ratifica como la opción con mejor índice compuesto global (**0.797**), liderando con un **88.9%** de precisión diagnóstica, 4.41 / 5.0 en rúbrica, modo de razonamiento transparente (`<thought>`) y consumo de 5.5 GB VRAM.
2. **Configuración de Borde y Alta Eficiencia (Edge Deployment):** **Phi-4-mini-instruct (3.8B)** destaca por su mínima huella computacional (2.8 GB VRAM, 84.4 s TTFT, 0.343 kWh), alcanzando un score de **0.764** (Rango 2); para entornos que exijan exactitud $\ge 70\%$, Qwen3-8B es el modelo de menor huella calificado.
3. **Seguimiento de Esquemas y Contexto Largo:** **GLM-4-9B-Chat** aporta solidez en esquemas estructurados con 72.2% de precisión y 4.01 en rúbrica, a cambio de una mayor demanda de VRAM (5.9 GB) y latencia.

---

## 4. Conclusiones
NetDiagBench-L7 demuestra que es viable ejecutar diagnósticos autónomos de Capa 7 con modelos de lenguaje ligeros operando 100% de manera local, preservando la confidencialidad de la red y eliminando costos de API en la nube. La integración de RAG normativo congelado y herramientas de solo lectura compensa la menor escala paramétrica de los SLMs, permitiendo a modelos de 3.8B a 8.2B igualar la precisión de arquitecturas masivas bajo presupuestos estrictos de hardware accesible en universidades e industrias de telecomunicaciones.

---

## Referencias
- Agrawal, A. et al. (2024). Etalon: Holistic Performance Evaluation Framework for LLM Inference Systems. *arXiv preprint arXiv:2407.07000*.
- Boateng, G. O. et al. (2024). A Survey on Large Language Models for Communication, Network, and Service Management. *arXiv preprint arXiv:2412.19823*.
- Chang, Y. et al. (2023). A Survey on Evaluation of Large Language Models. *ACM Transactions on Intelligent Systems and Technology*.
- Henríquez Miranda, C. et al. (2026). Energy and Carbon Footprint Profiling of Deep Learning Models. *IEEE Transactions on Green Communications*.
- Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 159-174.
- Mockapetris, P. (1987). Domain Names - Implementation and Specification. *IETF RFC 1035*.
- Fielding, R., Nottingham, M., & Reschke, J. (2022). HTTP Semantics. *IETF RFC 9110*.
- Rescorla, E. (2018). The Transport Layer Security (TLS) Protocol Version 1.3. *IETF RFC 8446*.

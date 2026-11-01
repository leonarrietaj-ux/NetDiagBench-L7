# Guía y Estructura de Presentación para Sustentación de Trabajo de Grado

**Título del Proyecto:**  
"Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"

**Institución:** Universidad de Pamplona — Facultad de Ingenierías y Arquitectura  
**Departamento:** Departamento de Electricidad, Electrónica, Sistemas y Telecomunicaciones (E.E.S.T.)  
**Programa:** Ingeniería de Telecomunicaciones / Sistemas  
**Autor:** Juan David León Arrieta  
**Director de Grado:** Mg. Richard Eliseo Mendoza Gáfaro  
**Duración Sugerida:** 20 minutos de exposición + 10 minutos de preguntas del jurado  

---

## Estructura de Diapositivas y Libreto de Sustentación

```mermaid
flowchart TD
    D1["1. Portada & Contexto"] --> D2["2. Planteamiento del Problema"]
    D2 --> D3["3. Pregunta & Objetivos"]
    D3 --> D4["4. Arquitectura de 7 Capas"]
    D4 --> D5["5. Catálogo de 18 Escenarios L7"]
    D5 --> D6["6. Selección de Modelos SLM (E1)"]
    D6 --> D7["7. RAG Bounded & Herramientas Read-Only"]
    D7 --> D8["8. Resultados del Benchmark (162 Corridas)"]
    D8 --> D9["9. Análisis Estadístico & Correlación"]
    D9 --> D10["10. Matriz Trade-Off & Elección Óptima"]
    D10 --> D11["11. Demostración en Vivo (Web/CLI)"]
    D11 --> D12["12. Conclusiones & Trabajo Futuro"]
    D12 --> D13["13. Banco de Preguntas del Jurado"]
```

---

### Diapositiva 1: Portada Institucional (1 min)
- **Contenido Visual:**
  - Logotipo institucional de la Universidad de Pamplona.
  - Título oficial completo del trabajo de grado.
  - Nombre del autor: Juan David León Arrieta.
  - Director: Mg. Richard Eliseo Mendoza Gáfaro.
  - Fecha: Septiembre 2026.
- **Puntos Clave del Discurso:**
  - Saludo formal a los jurados evaluadores y asistentes.
  - Introducción al tema: intersección entre ingeniería de redes IP, modelos de lenguaje de escala pequeña (SLMs) y metodología formal de benchmarking reproducible.

---

### Diapositiva 2: Planteamiento del Problema y Justificación (2 min)
- **Contenido Visual:**
  - Gráfico conceptual del stack TCP/IP resaltando la Capa de Aplicación (L7: DNS, HTTP/HTTPS, TLS).
  - Tres desafíos críticos identificados:
    1. *Opacidad y latencia en diagnóstico humano:* Los incidentes en L7 combinan registros distribuidos de múltiples servidores (BIND9, Nginx, APIs), elevando el MTTR (*Mean Time to Recovery*).
    2. *Inviabilidad de LLMs en la nube:* Fuga de datos confidenciales (topología de red, certificados, IPs privadas), costo recurrente prohibitivo de APIs y dependencia de conectividad WAN activa cuando justamente la red está degradada.
    3. *Falta de benchmarks reproducibles:* Inexistencia previa de entornos controlados y deterministas para evaluar la capacidad de diagnóstico en redes de modelos locales.
- **Puntos Clave del Discurso:**
  - "El diagnóstico en L7 es el eslabón más complejo de las operaciones de red. Llevar esta tarea a modelos locales no es solo una optimización de costos, es un requisito de privacidad, soberanía operativa y resiliencia."

---

### Diapositiva 3: Objetivos del Proyecto (1.5 min)
- **Contenido Visual:**
  - **Objetivo General:** Implementar un benchmark reproducible para evaluar el desempeño diagnóstico de fallas en servicios L7 sobre IP mediante modelos de lenguaje ligeros locales.
  - **Objetivos Específicos:**
    - **OE1:** Caracterizar y seleccionar la terna de SLMs bajo límite de 8 GB VRAM.
    - **OE2:** Diseñar el banco de 18 escenarios de falla controlada (DNS, HTTP, Gateway, TLS).
    - **OE3:** Desarrollar el asistente autónomo desacoplado en 7 capas con RAG y herramientas read-only.
    - **OE4:** Validar experimentalmente el sistema, analizar correlaciones estadísticas y fundamentar la configuración de mejor compromiso (*trade-off*).

---

### Diapositiva 4: Arquitectura del Sistema en 7 Capas (2.5 min)
- **Contenido Visual:**
  - Diagrama de flujo de las 7 capas desacopladas con contratos Pydantic:
    - `Capa 1 (Laboratorio)`: Escenarios YAML y telemetría de fallas inyectadas.
    - `Capa 2 (Pipeline Ingesta)`: Minero Drain3 de plantillas y ensamblador Jinja2.
    - `Capa 3 (RAG Bounded)`: Recuperador léxico BM25 sobre RFCs 1035, 9110, 8446 y SOPs (0.02 MB de RAM, límite ≤ 0.45 GB).
    - `Capa 4 (Inferencia Local)`: Cliente de inferencia Ollama/HTTP con telemetría de GPU/CPU y simulador determinista de respaldo.
    - `Capa 5 (Orquestación Agéntica)`: Ciclo hipótesis-verificación con herramientas read-only (`dig`, `curl`, `openssl`).
    - `Capa 6 (Interfaz)`: CLI `benchapp` en Typer y Dashboard interactivo en FastAPI.
    - `Capa 7 (Evaluador)`: Arnés de 162 corridas, métricas F1, rúbrica de explicabilidad, estimación energética y SciPy.
- **Puntos Clave del Discurso:**
  - Explicar el principio de "cero acoplamiento": si mañana se cambia el motor de inferencia o el protocolo de laboratorio, ninguna otra capa requiere refactorización.

---

### Diapositiva 5: Catálogo de 18 Escenarios de Falla L7 (2 min)
- **Contenido Visual:**
  - Matriz taxonómica de 18 fallas L7:
    - **DNS (5):** `DNS-NXD-01` (Registro ausente), `DNS-SRV-01` (Timeout en recursivo), `DNS-DEL-01` (Lame delegation), `DNS-REF-01` (Refused por ACL), `DNS-TRUNC-01` (Truncamiento EDNS0/TCP).
    - **HTTP / Web (3):** `HTTP-500-01` (Excepción 500), `HTTP-503-01` (Saturación de workers 503), `NET-LAT-01` (Latencia anómala tc/netem).
    - **API Gateway (6):** `HTTP-502-01` (Bad Gateway), `HTTP-504-01` (Gateway Timeout), `HTTP-ORIGIN-01` (Origin down), `HTTP-POOL-01` (Pool agotado), `HTTP-403-01` (Forbidden por WAF/ACL), `HTTP-429-01` (Rate Limit leaky bucket).
    - **Transporte y TLS (4):** `TLS-EXP-01` (Certificado expirado), `TLS-CHN-01` (Cadena incompleta), `TLS-SNI-01` (Hostname mismatch SNI), `TLS-CIPH-01` (Cipher suite handshake failure).
- **Puntos Clave del Discurso:**
  - "No son casos teóricos; representan el espectro exhaustivo de incidentes críticos en Centros de Operaciones de Red (NOC) y gateways de microservicios."

---

### Diapositiva 6: Selección de la Terna de Modelos (Entregable E1) (1.5 min)
- **Contenido Visual:**
  - Tabla de cribado de 12 modelos candidatos hacia la terna final:
    - **Phi-4-mini-instruct (3.8B, Microsoft):** Máxima eficiencia, apto para borde (2.8 GB VRAM).
    - **Qwen3-8B (8.2B, Alibaba):** Razonamiento reflexivo (`<thought>`), Apache 2.0 (5.5 GB VRAM).
    - **GLM-4-9B-Chat (9.0B, THUDM):** Especialista en seguimiento estricto de esquemas (5.9 GB VRAM).
  - Justificación de la cuantización `Q4_K_M GGUF` para garantizar ejecución estricta bajo el límite de 8 GB VRAM.

---

### Diapositiva 7: RAG Normativo y Agente Read-Only (2 min)
- **Contenido Visual:**
  - Comparación de consumo de memoria: Vectorstore denso convencional (~1.2 GB) vs. BM25 Bounded Retriever NetDiagBench-L7 (**0.02 MB**, reduciendo 60 veces la huella).
  - Flujo del Agente de Diagnóstico:
    - Formulación de hipótesis guiada por RFCs.
    - Ejecución contrastada de comandos de sólo lectura (`dig @10.0.1.10`, `curl -Iv`, `openssl s_client`).
    - Restricción de seguridad: no se otorgan privilegios de modificación o remediación activa (*Human-in-the-loop*).

---

### Diapositiva 8: Resultados Experimentales del Benchmark (162 Corridas Reales) (2.5 min)
- **Contenido Visual:**
  - Tabla consolidada de las 162 corridas locales en Ollama (3 modelos × 18 escenarios × 3 semillas):
    - **Precisión Diagnóstica:**
      - Qwen3-8B: **88.9%** (48/54 aciertos) — Líder absoluto en exactitud diagnóstica y aislamiento (68.5%).
      - GLM-4-9B-Chat: **72.2%** (39/54 aciertos) — Desempeño sólido con alta fidelidad de esquemas.
      - Phi-4-mini-instruct: **55.6%** (30/54 aciertos) — Eficiencia alta para escala compacta de 3.8B.
    - **Tasa Respaldada en Evidencia:** 88.9% en Qwen3; 83.3% en GLM-4; 77.8% en Phi-4-mini.
    - **Rúbrica de Calidad (0-5):** Qwen3-8B (**4.41**), GLM-4-9B (**4.01**), Phi-4-mini (**3.55**). $\kappa = 0.892$ (*Almost Perfect Agreement*).
    - **Diferenciación de Rendimiento en CPU Host:**
      - Phi-4-mini: TTFT de **84.4 s**, **4.44 tok/s**, latencia mediana **2.95 min** ($p_{50} = 177.2\text{ s}$), VRAM **2.8 GB**.
      - Qwen3-8B: TTFT de **154.9 s**, **3.58 tok/s**, latencia mediana **5.86 min** ($p_{50} = 351.5\text{ s}$), VRAM **5.5 GB**.
      - GLM-4-9B: TTFT de **180.4 s**, **3.07 tok/s**, latencia mediana **6.78 min** ($p_{50} = 407.1\text{ s}$), VRAM **5.9 GB**.

---

### Diapositiva 9: Análisis Correlacional y Significancia Estadística (2 min)
- **Contenido Visual:**
  - Resultados computados con `scipy.stats` (Tarea 4.1.2 sobre 162 muestras reales):
    - **Correlación de Pearson ($r$) y Spearman ($\rho$):**
      - Parámetros vs. Velocidad: $r = -0.9227, \rho = -0.9369$ ($p < 0.0001$, correlación inversa muy fuerte en CPU).
      - Parámetros vs. TTFT: $r = +0.9641, \rho = +0.9166$ ($p < 0.0001$, fuerte correlación directa de prefill).
      - Parámetros vs. Energía: $r = +0.9403, \rho = +0.8748$ ($p < 0.0001$).
      - Parámetros vs. Latencia Total: $r = +0.9228, \rho = +0.8625$ ($p < 0.0001$).
    - **Prueba No Paramétrica de Kruskal-Wallis:**
      - TTFT ($H = 135.61, p < 0.0001$), Tokens/s ($H = 141.34, p < 0.0001$), Latencia ($H = 122.54, p < 0.0001$), Energía ($H = 125.37, p < 0.0001$).
      - Demuestra de forma concluyente que las diferencias entre arquitecturas son estadísticamente significativas.

---

### Diapositiva 10: Análisis de Compromiso y Configuración Óptima (1.5 min)
- **Contenido Visual:**
  - Gráfico de cuadrantes *Eficiencia Computacional vs. Fidelidad Diagnóstica*:
  - **Veredicto Formal:**
    - **Mejor Compromiso Global (NOC / Operaciones Centrales):** **Qwen3-8B (Q4_K_M)**. Obtiene el score compuesto más alto (**0.797**), con **88.9%** de exactitud diagnóstica, 4.41/5.0 en rúbrica, razonamiento explícito (`<thought>`) y consumo de 5.5 GB VRAM.
    - **Máxima Eficiencia y Selección para Borde (Edge Deployment):** **Phi-4-mini-instruct (Q4_K_M)**. Score compuesto de **0.764** (Rango 2), 1.8× a 2.1× mayor velocidad, solo 2.8 GB VRAM y 0.343 kWh de energía.
    - **Especialización en Esquemas Estructurados:** **GLM-4-9B-Chat (Q4_K_M)** con **72.2%** de exactitud y 4.01/5.0 en rúbrica para contextos amplios.

---

### Diapositiva 11: Demostración Funcional en Vivo (2 min)
- **Acciones a Realizar en Vivo:**
  1. Abrir terminal y ejecutar diagnóstico puntual con Typer:
     ```bash
     benchapp run-scenario DNS-NXD-01 --model qwen3-8b --seed 42
     ```
  2. Abrir navegador en `http://localhost:8000`:
     - Mostrar selector de escenarios y modelos.
     - Ejecutar diagnóstico interactivo y ver traza de comandos de red (`dig`, `curl`).
     - Hacer clic en **"Ver Informe Benchmark (OE4)"** y **"Ver Análisis Correlacional (Tarea 4.1.2)"**.

---

### Diapositiva 12: Conclusiones y Trabajo Futuro (1.5 min)
- **Conclusiones:**
  - Se probó la viabilidad total de diagnóstico autónomo L7 con modelos locales bajo 8 GB VRAM.
  - La combinación de RAG normativo congelado y verificación read-only compensa la menor escala paramétrica de los SLMs.
  - Se entregan los 7 productos comprometidos (E1 a E7), 131 pruebas automatizadas y un catálogo ampliado de 18 escenarios L7.
- **Trabajo Futuro:**
  - Expansión a protocolos de capa 3/4 (BGP, OSPF, QUIC/HTTP3).
  - Integración de bucles de auto-remediación supervisada con políticas RBAC.
  - Despliegue en clusters distribuidos de telemetría eBPF.

---

## Banco de Preguntas Anticipadas del Jurado (Defense FAQ)

### Pregunta 1: "¿Por qué optó por un RAG léxico BM25 en lugar de embeddings densos vectoriales con ChromaDB/FAISS?"
> **Respuesta:** "Por dos razones metodológicas críticas: primero, la restricción presupuestaria de hardware del proyecto fija un límite estricto de $\le 0.45\text{ GB}$ de RAM para el subsistema RAG. Un modelo de embeddings como `all-MiniLM-L6-v2` más ChromaDB consume entre 400 y 1200 MB en memoria, reduciendo el margen disponible para el modelo de lenguaje. En cambio, nuestro BM25 léxico consume únicamente **0.02 MB**, es 100% determinista, no introduce latencia de GPU y garantiza coincidencia exacta sobre códigos de error y directivas normativas RFC (por ejemplo, RCODE 3 o HTTP 502)."

### Pregunta 2: "¿Cómo garantiza que el agente no altere los servicios de red al ejecutar comandos?"
> **Respuesta:** "La Capa 5 de Orquestación implementa un patrón estricto de solo lectura (*read-only execution*). Las únicas herramientas registradas y permitidas en el runtime agéntico son consultas de inspección pasiva (`dig` para DNS, `curl` con métodos seguros HEAD/GET y timeouts acotados, y `openssl s_client` para validación de certificados TLS). No existen herramientas de escritura (`iptables`, `systemctl`, `sed`, `docker stop`) accesibles por el modelo. La remediación queda bajo el paradigma *human-in-the-loop*."

### Pregunta 3: "¿Cómo se asegura la reproducibilidad si los modelos de lenguaje son intrínsecamente estocásticos?"
> **Respuesta:** "La reproducibilidad en NetDiagBench-L7 descansa sobre cuatro pilares:
> 1. Temperatura fijada en $0.0$ en el motor de inferencia.
> 2. Fijación estricta de semillas pseudoaleatorias declaradas (`[42, 1337, 2026]`).
> 3. Congelamiento de la ventana de registros inicial capturada en Capa 1 y del índice documental RAG.
> 4. Huella de hardware inmutable registrada automáticamente en cada fila del CSV de resultados."

### Pregunta 4: "¿Por qué seleccionaron Qwen3-8B si Phi-4-mini es más rápido y consume menos energía?"
> **Respuesta:** "Porque Qwen3-8B demostró la mayor eficacia diagnóstica de la terna (**88.9%** frente a 55.6% de Phi-4-mini y 72.2% de GLM-4) y la calificación más alta en la rúbrica explicativa (**4.41 / 5.0**), alcanzando el score de compromiso multicriterio más alto (**0.797**). Además, integra su bloque de pensamiento nativo (`<thought>`) que explicita el itinerario deductivo antes de formular el veredicto, operando de manera holgada con 5.5 GB de VRAM bajo el límite de 8 GB."

### Pregunta 5: "¿Cómo se calculó la estimación de energía y emisiones de CO₂e sin un medidor físico de pared?"
> **Respuesta:** "Adoptamos la metodología formal de Henríquez Miranda et al. (2026), modelando la potencia dinámica de la plataforma de referencia (TDP base de 60W para placa/CPU más la función de utilización de VRAM sobre la GPU de 8 GB hasta 115W). La energía en kWh se integra sobre la latencia real de inferencia y se multiplica por el factor de intensidad de carbono de la red eléctrica interconectada colombiana ($0.280\text{ kg CO}_2\text{e/kWh}$)."

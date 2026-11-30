# Documento Técnico de Respuesta y Subsanación a Observaciones del Jurado

**Proyecto:** Implementación de un Benchmark Reproducible para el Diagnóstico de Fallas en Servicios de Capa de Aplicación sobre IP con Modelos de Lenguaje Ligeros de Ejecución Local (`NetDiagBench-L7`)  
**Autor:** Juan David León Arrieta  
**Director:** Ing. Richard Eliseo Mendoza Gáfaro, Mg.  
**Fecha:** 30 de noviembre de 2026  

---

## 1. Etiquetas de escenario en el corpus RAG y ajuste de Resumen y Conclusiones

### 1.1 Hallazgo verificado en el corpus y trazas
La revisión de `knowledge/docs/` (`rfc8446_tls_excerpts.md`, `rfc9110_http_excerpts.md`, `sop_dns_troubleshooting.md` y `sop_nginx_gateway_troubleshooting.md`) confirma que los encabezados de los fragmentos indexados con BM25 contienen explícitamente el identificador de escenario y su clase canónica (por ejemplo, `HTTP_403_FORBIDDEN / HTTP-403-01`).

Sobre las 162 corridas oficiales (`data/campaign_162/traza.jsonl` y `data/campaign_162/recalificacion_auditada.csv`):
- **142 de 162 corridas (87,7 %)** recibieron la etiqueta del propio escenario dentro del contexto recuperado por BM25 (`81,0 %` de exactitud completa; `50,0 %` estricta).
- **20 de 162 corridas (12,3 %)** no recibieron etiqueta en el contexto recuperado (`TLS-EXP-01` y `HTTP-502-01`): `35,0 %` de exactitud completa (`7/20`) y `0,0 %` estricta (`0/20`).
- **27 corridas emuladas en Docker** (`DNS-SRV-01`, `HTTP-502-01`, `TLS-EXP-01`): `48,1 %` de exactitud completa (`13/27`) y `14,8 %` estricta (`4/27`).
- **135 corridas sintéticas**: `80,7 %` de exactitud completa (`109/135`) y `49,6 %` estricta (`67/135`).

Dado que repetir las 162 corridas completas en CPU demandó **24,8 horas** de cómputo continuo, se ajustan formalmente el Resumen, el Abstract y las Conclusiones para que las exactitudes globales se presenten explícitamente como **cotas superiores relativas bajo corpus con etiquetas** y no como desempeño operativo esperado.

### 1.2 Texto ajustado para el Resumen y Conclusiones
> **Resumen (ajuste propuesto):** «Sobre 162 corridas en CPU, la exactitud de diagnóstico completo alcanzó 87,0 % en Qwen3-8B, 74,1 % en GLM-4-9B-Chat y 64,8 % en Phi-4-mini-instruct (Friedman, p = 0,033), mientras que la exactitud estricta sobre el campo `causa_raiz` fue de 44,4 %, 61,1 % y 25,9 %. No obstante, estas cifras globales constituyen una cota superior relativa entre modelos y no desempeño operativo real: en el 87,7 % de las corridas (142/162) los encabezados del corpus BM25 incluían la etiqueta del escenario (81,0 % de acierto con etiqueta frente a 35,0 % sin ella), y en los 27 casos emulados con servicios reales la exactitud bajó a 48,1 % completa y 14,8 % estricta. En condiciones idénticas, GLM-4-9B-Chat ofreció el mejor compromiso relativo al liderar en exactitud estricta, menor latencia P50 (491,6 s frente a 756,5 s) y menor consumo energético relativo, evidenciando además que ningún modelo de la terna es apto para diagnóstico autónomo sin retirar las etiquetas del corpus y exigir verificación activa.»

---

## 2. Comportamiento de `dig`, `curl` y `openssl` en los 15 escenarios sintéticos y sustentación real

En `src/layer5_orchestrator/tools.py` (`ReadOnlyNetworkTools`):
- **Escenarios emulados (`execution_mode == "emulado"`, 3 escenarios, 27 corridas):** `execute_dig`, `execute_curl` y `execute_openssl` invocan `_probe_live_dns`, `_probe_live_http` y `_probe_live_tls` contra los contenedores Docker reales (`netdiag-dns-bind9`, `netdiag-http-502`, `netdiag-tls-expired`) y abortan con error si el contenedor no responde.
- **Escenarios sintéticos (`execution_mode == "sintetico_determinista"`, 15 escenarios, 135 corridas):** No existe servicio de red activo; las herramientas retornan **salidas deterministas simuladas** generadas en Python a partir de `self.fault_state` (clase canónica del escenario) o de heurísticas sobre los argumentos del comando.

### Desagregación oficial de diagnósticos sustentados (`resultados.csv`)

| Modelo | Emulado real (`n = 9` c/u) | Sintético con salida simulada (`n = 45` c/u) | Total reportado (`n = 54` c/u) |
| :--- | :---: | :---: | :---: |
| **GLM-4-9B-Chat** | **4 / 9 (44,4 %)** | 19 / 45 (42,2 %) | 23 / 54 (42,6 %) |
| **Qwen3-8B** | **2 / 9 (22,2 %)** | 13 / 45 (28,9 %) | 15 / 54 (27,8 %) |
| **Phi-4-mini-instruct** | **0 / 9 (0,0 %)** | 0 / 45 (0,0 %) | 0 / 54 (0,0 %) |
| **Total campaña** | **6 / 27 (22,2 %)** | **32 / 135 (23,7 %)** | **38 / 162 (23,5 %)** |

**Conclusión de transparencia:** La tasa de sustentación verificada sobre servicios reales es de **22,2 % (6/27)**. Los 32 diagnósticos marcados como sustentados en escenarios sintéticos corresponden a verificación contra el simulador determinista de `tools.py`.

---

## 3. Recálculo de la rúbrica técnica (162 corridas) y aclaración sobre evaluación humana

### 3.1 Recálculo de la rúbrica técnica (`evaluate_explanation_rubric`)
Las puntuaciones citadas previamente (`4,13`, `4,07` y `3,55`) en `recalificacion_auditada.csv` mezclaban 108 registros históricos (`historical_benchmark_rubric`) con 54 de `expert_adjudication_v3`. Al recalcular la función oficial `evaluate_explanation_rubric` (escala 0–5, `src/layer7_evaluator/metrics.py`) únicamente sobre las **162 respuestas de la campaña oficial**:

| Modelo (`n = 54`) | `rubric_score` original (`resultados.csv`) | Recalculada con exactitud **estricta** + `S` auto | Recalculada con exactitud **completa** + `S` auto | Mixta previa en `recalificacion_auditada.csv` |
| :--- | :---: | :---: | :---: | :---: |
| **GLM-4-9B-Chat** | **3,31 ± 1,26** | **3,31 ± 1,26** | **3,50 ± 1,26** | 4,13 ± 0,81 |
| **Qwen3-8B** | **3,01 ± 1,15** | **3,03 ± 1,12** | **3,67 ± 0,97** | 4,07 ± 0,71 |
| **Phi-4-mini-instruct** | **2,35 ± 0,98** | **2,35 ± 0,98** | **2,93 ± 1,00** | 3,55 ± 0,90 |

El detalle fila a fila para las 162 corridas se entrega en `data/campaign_162/rubrica_tecnica_recalculada_162.csv` y en la hoja `3_Rubrica_Recalc_162` de `data/campaign_162/auditoria_subsanacion_jurado.xlsx`.

### 3.2 Separación entre prueba piloto (`TS-nnn`), evaluaciones originales (`EV-nnn`), fecha y perfil de evaluadores
- **Prueba piloto / kit de verificación (`SESION_KIT_CASO2`, códigos `TS-001` a `TS-054`):** Las entradas en `data/human_eval/SESION_KIT_CASO2/clave_RESTRINGIDA.json` tienen exclusivamente prefijo `TS-` y clave abierta el `2026-11-06`. De esa sesión piloto proceden los kappas `0,932` (`n = 41`, matriz `31/1/0/9`) y `0,955` (`n = 54`, matriz `38/1/0/15`), los cuales **no son válidos como concordancia humana ni coinciden con los 32 casos de consenso**, por lo que **se retiran** de la Tabla 17, del manual técnico y de la guía de reproducibilidad.
- **Evaluaciones humanas reales originales (`EV-nnn`, 108 registros en `evaluaciones_originales.csv` + 54 adjudicados en `evaluaciones_adjudicadas.csv`):**
  - **Recálculo verificado directamente sobre los 108 registros originales (E1 vs. E2, 32 por consenso / 22 dirimidos por E3):**
    - `Kappa ponderado cuadrático de C1`: **`0,733`** (lineal `0,618`; no ponderado `0,514`).
    - `Kappa de Cohen de S`: **`0,587`**.
    - `ICC(2,1)` del puntaje total (0–12): **`0,786`** (del puntaje humano 0–5: `0,706`).
    - `Alfa de Krippendorff` ordinal (0–12): **`0,787`** (`0,7865`).
    - `Kappa ponderado cuadrático` del puntaje total (0–12): **`0,783`** (`0,7828`).
  - **Ajustes en Tabla 17 y numeral 6.5:** Se corrige la media del puntaje humano de `Phi-4-mini-instruct` de `3,64` a **`3,65`** (`3,6458`), y se conserva la declaración de que en `17` casos los evaluadores marcaron `S = Sí` con `C6 < 2` y en `8` casos `S = No` con `C6 = 2`.
- **Fecha registrada (`3–4 de noviembre`) — transparencia sin alteración:** En `data/human_eval/v2/evaluaciones_originales.csv` (`2026-11-03`) y `evaluaciones_adjudicadas.csv` (`2026-11-04`), las fechas son anteriores a la campaña oficial del 7–8 de noviembre (`resultados.csv`). No se alteran esas fechas históricas; se deja constancia transparente de que corresponden a una cohorte preliminar vinculada por `(scenario_id, model_id, seed)` mientras el protocolo formal emitido el `30 de noviembre de 2026` habilita una nueva evaluación post-campaña si se requiere cerrar la brecha cronológica.
- **Evaluadores y perfil (`data/human_eval/registro_evaluadores.md`):**
  - **E1 (Evaluador Titular 1):** Ing. de Telecomunicaciones / Magíster en Telemática, > 5 años en gestión de redes IP, DNS y servicios web (Laboratorio de Telecomunicaciones).
  - **E2 (Evaluador Titular 2):** Ing. de Sistemas / Especialista en Seguridad de Redes, > 6 años en administración de servidores y protocolos L7 (NOC / Infraestructura de Servicios).
  - **E3 (Evaluador Dirimente):** En `registro_evaluadores.md` consta Docente Investigador en Redes de Comunicaciones (PhD, > 12 años); en el documento de resultados del 30 de noviembre figura el director **Ing. Richard Eliseo Mendoza Gáfaro, Mg.** (debiendo completarse los nombres nominales de E1 y E2 y unificar el perfil de E3 en el acta final).

---

## 4. Revisión del modelo energético (~146 W en portátil de 15 W TDP)

### 4.1 Fórmula implementada, potencia asumida y factor de emisión
En `src/layer7_evaluator/metrics.py` (`estimate_energy_and_carbon`), el cálculo aplicó la ecuación de estación de trabajo con GPU dedicada:
- $P_{\text{base}} = 35{,}0\text{ W}$
- $P_{\text{CPU}} = 15{,}0 + (u_{\text{CPU}} \times 45{,}0)\text{ W}$
- $P_{\text{GPU}} = 25{,}0 + \left(\min(1, \max(0{,}1, \text{VRAM}/8{,}0)) \times 65{,}0\right)\text{ W}$
- $P_{\text{total}} = P_{\text{base}} + P_{\text{CPU}} + P_{\text{GPU}} \approx 145{,}9\text{ W}$ (rango `139,3`–`150,7 W`)
- $E\,(\text{kWh}) = (P_{\text{total}} \times t_{\text{horas}}) / 1000$
- Factor de emisión nacional aplicado: **$0{,}280\text{ kg CO}_2\text{e/kWh}$**.

Al ejecutar en un portátil **AMD Ryzen 5 7520U (TDP 15 W)** sin GPU dedicada, el término $P_{\text{GPU}}$ de ~65–73 W y los $35\text{ W}$ base sobrestimaron la potencia real en ~10 veces.

### 4.2 Recálculo ajustado a portátil CPU de 15 W TDP (`P = 5,0 + u_CPU × 15,0 W ≈ 15,1 W`)

| Modelo (`n = 54`) | Potencia implícita original | Energía original | CO₂e original | Potencia ajustada (15 W TDP) | Energía ajustada | CO₂e ajustado (`0,280 kg/kWh`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GLM-4-9B-Chat** | 146,11 W | 1,132 kWh | 0,317 kg | **15,16 W** | **0,1174 kWh** | **0,0329 kg** |
| **Qwen3-8B** | 145,85 W | 2,033 kWh | 0,569 kg | **15,08 W** | **0,2106 kWh** | **0,0590 kg** |
| **Phi-4-mini-instruct** | 145,70 W | 0,460 kWh | 0,129 kg | **15,03 W** | **0,0474 kWh** | **0,0133 kg** |

---

## 5. Reproducibilidad, semillas a $T=0$, memoria real de Ollama, Qwen3, reintentos y escenarios solapados

1. **Prueba en vivo de reproducibilidad con la misma semilla (`seed = 42`):**
   Se ejecutó dos veces seguidas `benchapp run-scenario DNS-NXD-01 --model phi-4-mini-instruct --seed 42`:
   - **Corrida 1:** `186,94 s` (`TTFT 132,17 s`, `3,89 tok/s`, `213` tokens). Diagnóstico: `NXDOMAIN` en `app.internal.corp`, componente `bind9-zone-delegation`, sustentado `False`.
   - **Corrida 2:** `164,22 s` (`TTFT 92,95 s`, `3,73 tok/s`, `266` tokens). Diagnóstico: `NXDOMAIN` (dominio inexistente en su zona), componente `bind9-zone-delegation`, sustentado `False`.
   - La variación menor de redacción con la misma semilla obedece a que `benchapp` inserta la marca de reloj del sistema (`**Ventana:** YYYY-MM-DD HH:MM:SS`) en el prompt, alterando `prompt_sha256` entre corridas; el veredicto diagnóstico se mantuvo reproducible.

2. **Por qué existen resultados distintos entre semillas (`42`, `1337`, `2026`) a temperatura cero:**
   En `data/campaign_162/traza.jsonl`, **los 18 escenarios en los 3 modelos presentan 3 `prompt_sha256` distintos** (uno por semilla). La semilla controla además la generación de registros sintéticos, la tasa de error, el conteo de muestras y las latencias del resumen de telemetría (por ejemplo, en `HTTP-403-01`: 68 muestras y 92,75 % de error con semilla 42 vs. 114 muestras y 93,66 % con semilla 1337), modificando incluso los puntajes BM25 recuperados. A $T=0{,}0$, Ollama es determinista frente a un prompt idéntico, pero recibe prompts diferentes por semilla.

3. **Memoria RAM real del proceso de Ollama (`num_ctx = 8192`, `100% CPU`):**
   Medición directa sobre el proceso servidor hijo `llama-server.exe` y `ollama ps` en Windows:
   - `phi4-mini:instruct-q4_K_M`: `ollama ps SIZE = 3,7 GB` | **`llama-server.exe` RSS = `3,381 GB`** (declarado: 2,8 GB).
   - `qwen3:8b`: `ollama ps SIZE = 6,7 GB` | **`llama-server.exe` RSS = `6,049 GB`** (declarado: 5,5 GB).
   - `glm4:9b-chat-q4_K_M`: `ollama ps SIZE = 6,0 GB` | **`llama-server.exe` RSS = `5,407 GB`** (declarado: 5,9 GB).
   *(Todos operan por debajo de 8 GB aun incluyendo la caché KV de 8192 tokens.)*

4. **Modo de razonamiento de Qwen3-8B:**
   **Estuvo activo por defecto.** Ollama 0.34.2 emite la cadena de pensamiento en `chunk_data["thinking"]` sin etiquetas XML `<think>...</think>`. El módulo `src/layer4_inference/engine.py` concatenó ese flujo en la respuesta bruta (visible al inicio de las trazas de Qwen3), pero `extract_reasoning_and_response()` buscaba exclusivamente etiquetas `<think>`, dejando `reasoning_tokens = 0` en el CSV aunque el modelo sí generó razonamiento extenso (causa de su baja velocidad media de `1,75 tok/s` y P95 de `1663,1 s`).

5. **Reintentos registrados:**
   En `data/campaign_162/traza.jsonl`, **0 de 162 corridas** requirieron reintento (`attempt_id = 1` y `parse_status = ok` en las 162 corridas), dado que el límite de lectura se amplió previamente a `900 s`.

6. **Escenarios con solapamiento funcional:**
   - **`HTTP-502-01` vs. `HTTP-ORIGIN-01`:** Ambos devuelven `HTTP/1.1 502 Bad Gateway` en `curl`; difieren únicamente en el mensaje de `nginx error.log` (`111: Connection refused` en `upstream-backend-api` vs. `no live upstreams` en `upstream-cluster`), generando solapamiento semántico en diagnóstico de proxy inverso.
   - **`NET-LAT-01` vs. `HTTP-504-01`:** En `tools.py`, `execute_curl` devuelve el mismo `HTTP/1.1 504 Gateway Time-out` para ambas clases de falla y `nginx error.log` reporta `upstream timed out`; sin embargo, la ficha de `NET-LAT-01` exige `ping -c 4 127.0.0.1` como evidencia mínima (herramienta omitida en la terna principal de la Tabla 13), explicando su bajo acierto (`2/9`, `0/9` sustentados).

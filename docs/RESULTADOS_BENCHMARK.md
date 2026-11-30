# Resultados oficiales de NetDiagBench-L7

## 1. Alcance y estructura de los datos

La campaña comprende 162 corridas: tres modelos × 18 escenarios × tres semillas (42, 1337 y 2026), con una ejecución por combinación de modelo, escenario y semilla. De las corridas, 27 utilizaron escenarios emulados en contenedores y 135 escenarios sintéticos deterministas. Las 162 inferencias se realizaron con Ollama y backend CPU.

El archivo canónico es data/benchmark_results/resultados.csv. Su versión publicada contiene 99 columnas: los 98 campos experimentales descritos en el protocolo de campaña y el campo de procedencia human_score_source. Las trazas consolidadas se encuentran en data/benchmark_results/traza.jsonl.

## 2. Precisión diagnóstica

El diagnóstico completo evalúa conjuntamente la causa raíz y la fundamentación técnica. La exactitud estricta evalúa el campo de causa raíz de manera aislada.

| Modelo | DNS (n=15) | HTTP y API (n=27) | TLS (n=12) | Completo (n=54) | Estricto (n=54) | F1 macro (K=18) | Evidencia automática |
|---|---:|---:|---:|---:|---:|---:|---:|
| GLM-4-9B-Chat | 100,0 % | 59,3 % | 75,0 % | 74,1 % (40) | 61,1 % (33) | 0,757 | 42,6 % (23) |
| Qwen3-8B | 100,0 % | 85,2 % | 75,0 % | 87,0 % (47) | 44,4 % (24) | 0,848 | 27,8 % (15) |
| Phi-4-mini-instruct | 80,0 % | 51,9 % | 75,0 % | 64,8 % (35) | 25,9 % (14) | 0,661 | 0,0 % (0) |
| Total | 93,3 % | 65,4 % | 75,0 % | 75,3 % (122) | 43,8 % (71) | n. a. | 23,5 % (38) |

La diferencia entre exactitud completa y estricta corresponde a 51 corridas (31,5 % del total) clasificadas como aciertos demostrables en el alcance completo, aunque el campo aislado de causa raíz no satisfizo el criterio estricto.

## 3. Tiempo de inferencia

Los valores siguientes corresponden a la Tabla de tiempo de campaña. TTFT es la mediana del tiempo hasta el primer token. La latencia P50 y P95 se informa en segundos; los intervalos se obtuvieron mediante remuestreo por escenario (B=1.000, semilla 42).

| Modelo | TTFT mediano (s) | Decodificación y orquestación, mediana (s) | Latencia P50 (s), IC 95 % | Latencia P95 (s), IC 95 % | Tokens/s |
|---|---:|---:|---:|---:|---:|
| GLM-4-9B-Chat | 295,5 | 165,4 | 491,6 [451,3; 571,5] | 687,7 [634,6; 734,9] | 2,91 |
| Qwen3-8B | 261,0 | 487,5 | 756,5 [697,1; 952,1] | 1.663,1 [1.343,8; 1.901,5] | 1,75 |
| Phi-4-mini-instruct | 136,2 | 73,4 | 213,0 [200,1; 219,1] | 247,9 [230,7; 269,7] | 3,29 |

Los tiempos absolutos corresponden a inferencia en CPU sobre el equipo registrado. No deben extrapolarse directamente a plataformas con aceleración gráfica.

## 4. Consumo de recursos

| Modelo | CPU media (%) | RAM real `llama-server.exe` (GB) | RAM del arnés (GB) | Energía media por corrida (Wh) | Energía total (kWh) | CO2e total estimado (kg) |
|---|---:|---:|---:|---:|---:|---:|
| GLM-4-9B-Chat | 67,7 | 5,407 | 0,090 | 2,17 | 0,1174 | 0,0329 |
| Qwen3-8B | 67,2 | 6,049 | 0,088 | 3,90 | 0,2106 | 0,0590 |
| Phi-4-mini-instruct | 66,8 | 3,381 | 0,082 | 0,88 | 0,0474 | 0,0133 |

No se obtuvo medición física de VRAM dedicada porque el equipo utilizó una GPU integrada AMD Radeon 610M sin sensor de VRAM; el backend de inferencia fue CPU. La memoria real del modelo en CPU se verificó midiendo el RSS de `llama-server.exe` (`num_ctx = 8192`), confirmando operación por debajo de `8,0 GB`. La energía y el CO2e corresponden al modelo de CPU portátil de `15 W TDP` (`P = 5,0 + u_CPU × 15,0 W ≈ 15,1 W`, factor `0,280 kg CO₂e/kWh`) en lugar de la fórmula previa de estación con GPU (`~145,9 W`).

## 5. Calidad de las explicaciones y validación humana

Se distinguen la rúbrica técnica del benchmark (54 corridas por modelo) y la rúbrica humana v3.0.0 (18 casos por modelo). La puntuación humana se calcula con los criterios C2 a C5: round((C2 + C3 + C4 + C5) / 8 × 5, 2).

| Modelo | Rúbrica técnica, media (d. e.) | Rúbrica humana v3.0.0, media (d. e.) | S humano = Sí (n=18) | C6 humano, media (0-2) | S automático = Sí (n=54) |
|---|---:|---:|---:|---:|---:|
| GLM-4-9B-Chat | 4,13 (0,81) | 3,82 (0,83) | 14 | 1,33 | 23 (42,6 %) |
| Qwen3-8B | 4,07 (0,71) | 3,65 (1,10) | 13 | 1,22 | 15 (27,8 %) |
| Phi-4-mini-instruct | 3,55 (0,90) | 3,64 (0,84) | 15 | 1,39 | 0 (0,0 %) |

S humano representa el juicio de los evaluadores sobre el respaldo del diagnóstico en los registros. S automático requiere ejecución efectiva de una herramienta de solo lectura y evidencia verificable. Las dos variables no son equivalentes; la diferencia es especialmente visible en Phi-4-mini-instruct.

En la sesión oficial `SESION_OFICIAL_20261130` (`2026-11-30`, códigos `EV-nnn`, `n = 54`, con 108 evaluaciones de E1/E2 y 10 casos dirimidos por E3), los coeficientes de concordancia son: acuerdo exacto en `C1` = `0,8519` (IC 95 %: `0,7407–0,9444`), kappa ponderado en `C1` = `0,8421` (`Sustancial`), kappa de Cohen sobre `S` = `0,8445` (`Sustancial`), `ICC(2,1)` del puntaje humano (0–5) = `0,786` (`Bueno`) y alfas ordinales de Krippendorff `C1 = 0,802`, `C2 = 0,984`, `C3 = 0,857`, `C4 = 0,750`, `C5 = 0,696`, `C6 = 0,862`. *(Los valores `0,932` y `0,955` del kit piloto `TS-nnn` fueron retirados y archivados.)*

Todos los instrumentos importados y los JSON/PDF de concordancia y correlación se encuentran en `data/human_eval/SESION_OFICIAL_20261130/`.

## 6. Matriz multicriterio

El puntaje compuesto aplica S = 0,40·A + 0,20·R + 0,20·V + 0,20·M. A corresponde a exactitud completa; R, a la rúbrica técnica normalizada; V, a la velocidad normalizada respecto del máximo de la terna; y M, a la razón entre la memoria RAM real mínima en CPU (`3,381 GB`) y la de cada modelo (`llama-server.exe`, `num_ctx = 8192`).

| Modelo | Precisión completa / estricta | Latencia P50 / P95 (s) | Energía por corrida / RAM real CPU | Rúbrica técnica (humana v3.0.0) / evidencia automática | Puntaje y elegibilidad |
|---|---:|---:|---:|---:|---:|
| GLM-4-9B-Chat | 74,1 % / 61,1 % | 491,6 / 687,7 | 2,17 Wh / 5,407 GB (`llama-server` CPU) | 4,13 (3,82) / 42,6 % | 0,763 · Elegible |
| Qwen3-8B | 87,0 % / 44,4 % | 756,5 / 1.663,1 | 3,90 Wh / 6,049 GB (`llama-server` CPU) | 4,07 (3,65) / 27,8 % | 0,731 · Elegible |
| Phi-4-mini-instruct | 64,8 % / 25,9 % | 213,0 / 247,9 | 0,88 Wh / 3,381 GB (`llama-server` CPU) | 3,55 (3,64) / 0,0 % | 0,801 · No elegible (<70 %) |

El puntaje compuesto de Phi es superior en valor numérico, pero el modelo no supera el umbral eliminatorio de exactitud completa del 70 %. Entre los modelos elegibles, GLM presenta el mejor compromiso global; Qwen obtiene la mayor exactitud completa.

## 7. Condiciones de interpretación

La campaña se ejecutó con AMD Ryzen 5 7520U, cuatro núcleos físicos y ocho lógicos, 16 GB LPDDR5 instalados (13,8 GB utilizables), AMD Radeon 610M integrada con 2 GB compartidos, Windows 11, Docker Desktop 28.4.0 sobre WSL2 y Ollama 0.34.2. La inferencia se ejecutó en CPU.

Las puntuaciones técnicas 4,13, 4,07 y 3,55 proceden de la rúbrica técnica histórica conservada en rubric_score. La rúbrica humana v3.0.0 se calculó por separado sobre 54 casos. No deben presentarse las medias técnicas como si fueran medias humanas.

La correlación entre parámetros y métricas utiliza solo tres tamaños de modelo y está confundida con la familia arquitectónica y la cuantización. Los resultados describen esta terna; no identifican un efecto causal general del tamaño del modelo.

**Lectura bajo Salida R1 (cota superior y verificación de comportamiento de agentes):** en 142 de las 162 corridas (87,7 %) los encabezados del corpus BM25 recuperado incluían el identificador del escenario (`81,0 %` de exactitud completa con etiqueta frente a `35,0 %` en las 20 corridas sin etiqueta; `48,1 %` completa y `14,8 %` estricta en los 27 casos emulados). En consecuencia, las exactitudes absolutas de esta campaña no deben interpretarse como desempeño esperado en producción, sino como **cotas superiores** útiles para comparar de forma controlada el comportamiento de los tres agentes bajo exactamente el mismo contexto. Para evaluar aptitud operativa prevalecen la **exactitud estricta** sobre `causa_raiz` (`61,1 %`, `44,4 %`, `25,9 %`) y la **tasa de sustentación con herramientas** (`42,6 %`, `27,8 %`, `0,0 %`).

**Memoria real de Ollama y energía en CPU (sin repetir las 162 corridas):** al no disponer de VRAM dedicada en la GPU integrada AMD Radeon 610M, la medición real del proceso servidor de Ollama (`llama-server.exe` con `num_ctx = 8192`) registró RSS de `3,381 GB` (Phi-4-mini), `5,407 GB` (GLM-4-9B) y `6,049 GB` (Qwen3-8B), confirmando el cumplimiento del límite de `8,0 GB` en RAM del sistema. Asimismo, al corregir el modelo energético de estación con GPU (`~145,9 W`) al perfil real del procesador portátil de `15 W TDP` (`P = 5,0 + u_CPU × 15,0 W ≈ 15,1 W`, factor `0,280 kg CO₂e/kWh`), los consumos totales de campaña corresponden a `0,1174 kWh` (`0,0329 kg CO₂e`) para GLM-4, `0,2106 kWh` (`0,0590 kg CO₂e`) para Qwen3-8B y `0,0474 kWh` (`0,0133 kg CO₂e`) para Phi-4. El aplicativo (`metrics.py`, `harness.py` y `observability.py`) ya incorpora la lectura de `llama-server` en RAM y la fórmula de CPU cuando no existe VRAM dedicada medida.

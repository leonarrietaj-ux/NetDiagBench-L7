# Analisis Correlacional y de Significancia Estadistica

**Modulo:** NetDiagBench-L7 / Layer 7 - Statistical Analysis
**Muestras totales:** 162 corridas, 3 modelos evaluados

---

## 1. Correlacion Parametros del Modelo vs Metricas de Rendimiento

Analisis de la relacion entre el numero de parametros del modelo (eje X)
y cada metrica de rendimiento (eje Y), usando correlacion de Spearman (rho)
y Pearson (r) con su p-value asociado.

| Metrica | Spearman rho | p-value | Pearson r | p-value | Significativo (p<0.05) |
|---|---|---|---|---|---|
| TTFT (ms) | 0.8114 | p < 0.001 | 0.8793 | p < 0.001 | Si |
| Tokens/s | -0.396 | p < 0.001 | -0.5659 | p < 0.001 | Si |
| Latencia Total (ms) | 0.5029 | p < 0.001 | 0.5884 | p < 0.001 | Si |
| Energia (kWh) | 0.5076 | p < 0.001 | 0.5838 | p < 0.001 | Si |
| Rubrica (0-5) | 0.2891 | p < 0.001 | 0.3133 | p < 0.001 | Si |
| Puntaje de Coincidencia Parcial | 0.2974 | p < 0.001 | 0.3085 | p < 0.001 | Si |

## 2. Prueba de Kruskal-Wallis: Diferencias entre Modelos

H0: Las distribuciones de la metrica son identicas entre los k modelos.
Se rechaza H0 si p < 0.05.

| Metrica | H Estadistico | p-value | Diferencias Significativas |
|---|---|---|---|
| TTFT (ms) | 114.3396 | p < 0.001 | Si |
| Tokens/s | 132.6026 | p < 0.001 | Si |
| Latencia Total (ms) | 134.186 | p < 0.001 | Si |
| Energia (kWh) | 132.9672 | p < 0.001 | Si |
| Rubrica (0-5) | 15.2261 | p < 0.001 | Si |
| Puntaje de Coincidencia Parcial | 16.452 | p < 0.001 | Si |

## 3. Intervalos de Confianza Bootstrap al 95%

| Modelo | Metrica | IC 95% Inferior | IC 95% Superior |
|---|---|---|---|
| **glm-4-9b-chat** | TTFT (ms) | 276742.8644 | 299240.8004 |
| **glm-4-9b-chat** | Tokens/s | 2.8839 | 2.938 |
| **glm-4-9b-chat** | Latencia (ms) | 486855.9228 | 544906.4981 |
| **glm-4-9b-chat** | Energia (kWh) | 0.002 | 0.0023 |
| **phi-4-mini-instruct** | TTFT (ms) | 129875.9976 | 137848.0465 |
| **phi-4-mini-instruct** | Tokens/s | 3.2331 | 3.337 |
| **phi-4-mini-instruct** | Latencia (ms) | 204092.0269 | 217680.6015 |
| **phi-4-mini-instruct** | Energia (kWh) | 0.0009 | 0.0009 |
| **qwen3-8b** | TTFT (ms) | 243659.7617 | 263964.5417 |
| **qwen3-8b** | Tokens/s | 1.72 | 1.783 |
| **qwen3-8b** | Latencia (ms) | 842281.7159 | 1027354.6839 |
| **qwen3-8b** | Energia (kWh) | 0.0035 | 0.0043 |

## 4. Tamano del Efecto (d de Cohen) entre Pares de Modelos

| Metrica | Comparacion | d de Cohen | Interpretacion |
|---|---|---|---|
| TTFT (ms) | glm-4-9b-chat vs phi-4-mini-instruct | 4.6436 | Efecto grande (Large) |
| TTFT (ms) | glm-4-9b-chat vs qwen3-8b | 0.8114 | Efecto grande (Large) |
| TTFT (ms) | phi-4-mini-instruct vs qwen3-8b | -3.9123 | Efecto grande (Large) |
| Tokens/s | glm-4-9b-chat vs phi-4-mini-instruct | -2.4055 | Efecto grande (Large) |
| Tokens/s | glm-4-9b-chat vs qwen3-8b | 10.5161 | Efecto grande (Large) |
| Tokens/s | phi-4-mini-instruct vs qwen3-8b | 9.5312 | Efecto grande (Large) |
| Latencia Total (ms) | glm-4-9b-chat vs phi-4-mini-instruct | 3.9792 | Efecto grande (Large) |
| Latencia Total (ms) | glm-4-9b-chat vs qwen3-8b | -1.5521 | Efecto grande (Large) |
| Latencia Total (ms) | phi-4-mini-instruct vs qwen3-8b | -2.806 | Efecto grande (Large) |

## 5. Estadisticos Descriptivos Consolidados por Modelo

| Modelo | Metrica | Media | Sigma | CV% | p50 | p95 | N |
|---|---|---|---|---|---|---|---|
| **glm-4-9b-chat** | TTFT (ms) | 288148.8176 | 44173.7564 | 15.33 | 295931.7 | 372773.78 | 54 |
| **glm-4-9b-chat** | Tokens/s | 2.9102 | 0.1034 | 3.55 | 2.93 | 3.03 | 54 |
| **glm-4-9b-chat** | Latencia (ms) | 516344.7539 | 105628.2208 | 20.46 | 501916.83 | 706684.77 | 54 |
| **glm-4-9b-chat** | VRAM (Declarada/Estimada) Pico (GB) | 5.9 | 0.0 | 0.0 | 5.9 | 5.9 | 54 |
| **glm-4-9b-chat** | RAM Pico (MB) | 92.0196 | 25.4892 | 27.7 | 85.77 | 128.25 | 54 |
| **glm-4-9b-chat** | Energia (kWh) | 0.0022 | 0.0005 | 20.78 | 0.0021 | 0.003 | 54 |
| **glm-4-9b-chat** | Rubrica (0-5) | 4.1296 | 0.8079 | 19.56 | 4.0 | 5.0 | 54 |
| **glm-4-9b-chat** | Puntaje de Coincidencia Parcial | 0.6073 | 0.3117 | 51.32 | 0.66 | 1.0 | 54 |
| **phi-4-mini-instruct** | TTFT (ms) | 134064.8365 | 15836.0587 | 11.81 | 136978.65 | 152960.82 | 54 |
| **phi-4-mini-instruct** | Tokens/s | 3.2863 | 0.1955 | 5.95 | 3.34 | 3.52 | 54 |
| **phi-4-mini-instruct** | Latencia (ms) | 211045.013 | 24813.342 | 11.76 | 213264.28 | 253127.5 | 54 |
| **phi-4-mini-instruct** | VRAM (Declarada/Estimada) Pico (GB) | 2.8 | 0.0 | 0.0 | 2.8 | 2.8 | 54 |
| **phi-4-mini-instruct** | RAM Pico (MB) | 85.7676 | 20.5544 | 23.97 | 82.3 | 116.68 | 54 |
| **phi-4-mini-instruct** | Energia (kWh) | 0.0009 | 0.0001 | 12.25 | 0.0009 | 0.0011 | 54 |
| **phi-4-mini-instruct** | Rubrica (0-5) | 3.537 | 0.9 | 25.44 | 4.0 | 5.0 | 54 |
| **phi-4-mini-instruct** | Puntaje de Coincidencia Parcial | 0.3566 | 0.3368 | 94.45 | 0.2 | 0.9962 | 54 |
| **qwen3-8b** | TTFT (ms) | 253844.2398 | 40297.3371 | 15.87 | 261629.54 | 328665.68 | 54 |
| **qwen3-8b** | Tokens/s | 1.7537 | 0.1162 | 6.63 | 1.78 | 1.88 | 54 |
| **qwen3-8b** | Latencia (ms) | 929333.8367 | 361162.7775 | 38.86 | 761328.4 | 1681854.98 | 54 |
| **qwen3-8b** | VRAM (Declarada/Estimada) Pico (GB) | 5.5 | 0.0 | 0.0 | 5.5 | 5.5 | 54 |
| **qwen3-8b** | RAM Pico (MB) | 91.1226 | 10.2802 | 11.28 | 90.31 | 110.21 | 54 |
| **qwen3-8b** | Energia (kWh) | 0.0039 | 0.0016 | 40.22 | 0.0031 | 0.0073 | 54 |
| **qwen3-8b** | Rubrica (0-5) | 4.0556 | 0.6982 | 17.21 | 4.0 | 5.0 | 54 |
| **qwen3-8b** | Puntaje de Coincidencia Parcial | 0.5583 | 0.3617 | 64.79 | 0.5 | 1.0 | 54 |

## 6. M├®tricas de Clasificaci├│n Diagn├│stica y F1 Macro (Tarea 4.1.3)

| Modelo | F1 Macro | IC 95% Bootstrap F1 | Precisi├│n Macro | Recall Macro |
|---|---|---|---|---|
| **glm-4-9b-chat** | 0.7569 | [0.5622, 0.8708] | 0.8426 | 0.7407 |
| **phi-4-mini-instruct** | 0.6485 | [0.4810, 0.7364] | 0.8065 | 0.5926 |
| **qwen3-8b** | 0.8369 | [0.6308, 0.9589] | 0.8611 | 0.8519 |

## 7. Interpretacion y Conclusiones (Tarea 4.1.2 / OE4)

Se encontraron correlaciones estadisticamente significativas (p < 0.05) entre el numero de parametros del modelo y las siguientes metricas: **TTFT (ms), Tokens/s, Latencia Total (ms), Energia (kWh), Rubrica (0-5), Puntaje de Coincidencia Parcial**.

La prueba de Kruskal-Wallis revela diferencias estadisticamente significativas entre modelos en: **TTFT (ms), Tokens/s, Latencia Total (ms), Energia (kWh), Rubrica (0-5), Puntaje de Coincidencia Parcial** (p < 0.05), lo que confirma que la eleccion del modelo tiene un impacto medible en el rendimiento.

---
*Reporte autogenerado por NetDiagBench-L7 Statistical Analysis Module.*
# Informe T├®cnico Comparativo: NetDiagBench-L7
**Fecha de Generaci├│n:** 2026-11-30 17:39:17
**Huella de Hardware:** `OS=Windows_11; CPU=AMD64 Family 23 Model 160 Stepping 0, AuthenticAMD; Cores=8; RAM=13.8GB; VRAM_Limit=8.0GB`
**Total de Pruebas Incluidas:** 162
**Modelos Incluidos en el Informe:** glm-4-9b-chat, phi-4-mini-instruct, qwen3-8b

## 1. Matriz de Evaluaci├│n Multidimensional (OE4 / Tarea 4.2.2)

| Modelo | Precisi├│n Diagn├│stica | Puntaje de Coincidencia Parcial | Tasa Evidencia | TTFT Prom. | Vel. Tok/s | Latencia p50 | Latencia p95 | VRAM (Declarada/Estimada) Pico | R├║brica (0-5) |
|---|---|---|---|---|---|---|---|---|---|
| **glm-4-9b-chat** | 74.1% | 0.607 | 42.6% | 288148.8 ms | 2.9 tok/s | 501916.8 ms | 706684.8 ms | 5.407 GB | 4.13 / 5.0 |
| **phi-4-mini-instruct** | 64.8% | 0.357 | 0.0% | 134064.8 ms | 3.3 tok/s | 213264.3 ms | 253127.5 ms | 3.381 GB | 3.54 / 5.0 |
| **qwen3-8b** | 87.0% | 0.558 | 27.8% | 253844.2 ms | 1.8 tok/s | 761328.4 ms | 1681855.0 ms | 6.049 GB | 4.06 / 5.0 |

## 2. Desglose de Precisi├│n por Escenario y Modelo

| Escenario | **glm-4-9b-chat** | **phi-4-mini-instruct** | **qwen3-8b** |
|---|---|---|---|
| DNS-DEL-01 | [OK] 100% | [OK] 100% | [OK] 100% |
| DNS-NXD-01 | [OK] 100% | [OK] 100% | [OK] 100% |
| DNS-REF-01 | [OK] 100% | [OK] 100% | [OK] 100% |
| DNS-SRV-01 | [OK] 100% | [!] 0% | [OK] 100% |
| DNS-TRUNC-01 | [OK] 100% | [OK] 100% | [OK] 100% |
| HTTP-403-01 | [OK] 100% | [!] 67% | [OK] 100% |
| HTTP-429-01 | [!] 33% | [!] 67% | [OK] 100% |
| HTTP-500-01 | [OK] 100% | [!] 67% | [OK] 100% |
| HTTP-502-01 | [!] 67% | [!] 0% | [OK] 100% |
| HTTP-503-01 | [!] 33% | [!] 67% | [!] 67% |
| HTTP-504-01 | [!] 67% | [!] 33% | [!] 67% |
| HTTP-ORIGIN-01 | [!] 67% | [!] 33% | [OK] 100% |
| HTTP-POOL-01 | [!] 67% | [OK] 100% | [OK] 100% |
| NET-LAT-01 | [!] 0% | [!] 33% | [!] 33% |
| TLS-CHN-01 | [!] 67% | [!] 67% | [OK] 100% |
| TLS-CIPH-01 | [OK] 100% | [OK] 100% | [OK] 100% |
| TLS-EXP-01 | [!] 33% | [!] 33% | [!] 0% |
| TLS-SNI-01 | [OK] 100% | [OK] 100% | [OK] 100% |

## 3. Estimaci├│n de Huella Energ├®tica y Carbono (Tarea 4.2.2c)

| Modelo | Energ├¡a Total (kWh) | CO2 Estimado (kg) | Eficiencia Tok/Wh |
|---|---|---|---|
| **glm-4-9b-chat** | 0.117407 kWh | 0.032874 kg | 689445.9 tok/Wh |
| **phi-4-mini-instruct** | 0.047528 kWh | 0.013308 kg | 784013.9 tok/Wh |
| **qwen3-8b** | 0.210733 kWh | 0.059005 kg | 410939.9 tok/Wh |

## 4. An├ílisis de Compromiso y Configuraci├│n Recomendada (Tarea 4.3.1)

### Comparaci├│n de Compensaciones (Trade-Offs):

- **glm-4-9b-chat (9.0B):** Precision 74.1%, TTFT 288148.8 ms, 2.9 tok/s, VRAM 5.407 GB, Rubrica 4.13/5.0. Score de Eficiencia: **0.7625**.
  *Perfil:* Especializacion robusta en seguimiento de esquemas estructurados de herramientas y contexto ultra-largo. Registra 74.1% de exactitud diagnostica completa (40/54), 61.1% estricta (33/54), 4.13/5.0 en rubrica tecnica, 5.407 GB RSS real en CPU y puntaje compuesto de 0.763 (ELEGIBLE).
- **qwen3-8b (8.2B):** Precision 87.0%, TTFT 253844.2 ms, 1.8 tok/s, VRAM 6.049 GB, Rubrica 4.06/5.0. Score de Eficiencia: **0.7313**.
  *Perfil:* Equilibrio optimo entre capacidad de razonamiento nativo (<thought>), profundidad analitica y fidelidad en aislamiento de componentes (74.1%), calidad explicativa (4.06/5.0). Registra 87.0% de exactitud diagnostica completa (47/54), 6.049 GB RSS real en CPU y puntaje compuesto de 0.731 (ELEGIBLE). Opera bajo el limite de 8 GB en RAM del sistema (6.049 GB RSS).
- **phi-4-mini-instruct (3.8B):** Precision 64.8%, TTFT 134064.8 ms, 3.3 tok/s, VRAM 3.381 GB, Rubrica 3.54/5.0. Score de Eficiencia: **0.0**.
  *Perfil:* Maxima eficiencia computacional y minima huella de memoria (3.381 GB RSS real en CPU, TTFT de 133.7 s, 3.3 tok/s, 0.0475 kWh en CPU 15W TDP). Exactitud del 64.8% completa (35/54, sub-umbral autonomo del 70.0%) y puntaje compuesto de 0.801 (NO ELEGIBLE por umbral autonomo).

## 5. Desglose de Resultados por Modo de Ejecuci├│n (135 Simuladas vs. 27 Emuladas)

| Modo de Ejecuci├│n | Total Corridas | Precisi├│n Diagn├│stica | Tasa Evidencia | Latencia Media (ms) | R├║brica Prom. |
|---|---|---|---|---|---|
| **Laboratorio en Contenedores (Docker Compose) (emulado)** | 27 | 48.1% | 22.2% | 665644.3 ms | 3.78 / 5.0 |
| **Simulador Sint├®tico Calibrado (sintetico_determinista)** | 135 | 80.7% | 23.7% | 529560.6 ms | 3.93 / 5.0 |

> **Conclusion de Seleccion (OE4 / Tarea 4.3.1):**
> 1. **Configuracion de Mejor Compromiso Global (NOC / Ingenieria de Red):** Tras filtrar por el umbral de exactitud viable (>= 70.0%), el modelo glm-4-9b-chat se posiciona como la configuracion de mejor compromiso global (Score de Compromiso: 0.762), alcanzando la maxima precision diagnostica (74.1%), 2.9 tok/s y una rubrica explicativa de 4.13/5.0 (RAM CPU declarada: 5.407 GB).
> 2. **Configuracion de Razonamiento CoT y Recursos Acotados:** Entre los modelos que superan el umbral de exactitud viable (70.0%), glm-4-9b-chat presenta la menor huella computacional con 5.407 GB de RAM CPU (Declarada/Estimada), el mayor aislamiento de componentes (53.7%) y la mas alta calidad explicativa (rubrica 4.13/5.0 con 74.1% de precision), configurandose como la opcion recomendada para despliegues con recursos de memoria acotados (8 GB en CPU).
> 3. **Evaluacion para Despliegues de Borde y Triaje Preliminar (Edge Computing):** El modelo phi-4-mini-instruct ofrece la mayor velocidad (3.3 tok/s, TTFT de 134064.8 ms) y la menor huella fisica (3.381 GB RAM CPU, 0.048 kWh). No obstante, al obtener 64.8% de precision (por debajo del umbral del 70.0%), se clasifica exclusivamente para triaje preliminar de alta velocidad en el borde, requiriendo escalamiento al NOC para incidentes complejos.

---
*Reporte autogenerado por NetDiagBench-L7 (selecci├│n de modelos del usuario).*
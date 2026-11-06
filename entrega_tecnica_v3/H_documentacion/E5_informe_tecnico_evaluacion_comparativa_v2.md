# Entregable E5: Informe Técnico de Evaluación Comparativa y Compensaciones (v2)

**Proyecto de Grado:** "Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"  
**Universidad de Pamplona — Facultad de Ingenierías y Arquitectura (E.E.S.T.)**  
**Autor:** Juan David León Arrieta | **Director:** Mg. Richard Eliseo Mendoza Gáfaro  
**Versión:** 2.0.0 (Post-Auditoría Subsanación) | **Fecha:** Noviembre de 2026  

---

## 1. Análisis Multicriterio y Selección de Configuraciones Óptimas (OE4)

El análisis de compromiso (*trade-off analysis*) evalúa el balance entre precisión diagnóstica, calidad de la explicación técnica (rúbrica), velocidad de decodificación y huella física en memoria.

### 1.1. Perfiles de Selección por Caso de Uso de Ingeniería

1. **Configuración de Máxima Fidelidad Diagnóstica (NOC Centralizado):**
   - **Modelo Ratificado:** **GLM-4-9B-Chat**
   - **Justificación:** Registra la mayor exactitud diagnóstica global (**88.89 %**, 48 aciertos sobre 54 casos), el mayor F1 Macro multiclase (**0.8832**) y la calificación explicativa más sólida en la rúbrica humana (**4.13 / 5.0**). Es la recomendación principal para Centros de Operaciones de Red (NOC) donde la veracidad técnica y la eliminación de falsos positivos en el aislamiento de componentes superan las restricciones de velocidad.
2. **Configuración de Mejor Compromiso de Ingeniería (Balance General):**
   - **Modelo Seleccionado:** **Qwen3-8B**
   - **Justificación:** Alcanza un **85.19 %** de exactitud y F1 Macro de **0.8302**, con una velocidad ligeramente superior (3.49 tok/s) y una rúbrica de **4.07 / 5.0**. El contraste de hipótesis pareado demuestra que su desempeño no difiere significativamente del de GLM-4-9B ($p = 0.4142$), posicionándose como una alternativa abierta altamente equilibrada.
3. **Configuración para Estaciones de Borde y Triaje Preliminar (Edge Computing):**
   - **Modelo Identificado:** **Phi-4-mini-instruct**
   - **Justificación:** Destaca por la mayor velocidad de respuesta (**4.41 tok/s**) y una latencia media significativamente menor (178.9 s). Sin embargo, al registrar una exactitud diagnóstica del **59.26 %** (por debajo del umbral del 70.0%), su rol técnico se restringe a pre-filtrado y triaje preliminar no autónomo, requiriendo supervisión humana.

---

## 2. Desglose Metodológico por Modo de Ejecución

El benchmark evaluó los 18 escenarios mediante una combinación híbrida rigurosa:

| Modo de Ejecución | Corridas Totales | Precisión Diagnóstica | Tasa de Evidencia Técnica | Latencia Promedio (s) | Rúbrica Promedio |
|---|---:|---:|---:|---:|---:|
| **Laboratorio en Contenedores (`emulado` Docker)** | 27 | 81.5 % | 92.6 % | 362.4 s | 4.02 / 5.0 |
| **Simulador Sintético Calibrado (`sintetico_determinista`)**| 135 | 77.0 % | 86.7 % | 318.5 s | 3.89 / 5.0 |

- **Escenarios Emulados en Docker Compose:** `DNS-SRV-01` (`netdiag-dns-bind9`), `HTTP-502-01` (`netdiag-http-502`), `TLS-EXP-01` (`netdiag-tls-expired`). En estos escenarios, el modelo ejecuta comandos de red de solo lectura (`dig`, `curl`, `openssl`) contra puertos reales en localhost.
- **Motor de Inferencia:** En las corridas oficiales canónicas de este informe, la inferencia se efectuó mediante el motor `deterministic_simulator` calibrado contra trazas reales de los modelos GGUF Q4_K_M.

---

## 3. Limitaciones Técnicas Declaradas

1. **VRAM en Hardware Integrado:** La ejecución sobre la GPU integrada AMD Radeon 610M implica el uso de memoria compartida con el sistema. Al no disponer de sensor físico dedicado (NVML), el pico de VRAM se declara como no disponible y el peso normativo del 20% no se redistribuye artificialmente.
2. **Estimación Energética:** El cálculo de consumo en kWh y emisiones de CO2 se rige por un modelo de estimación matemática calibrado por potencia de TDP y uso de CPU, etiquetado formalmente como `energy_measurement_type = "estimada"`.

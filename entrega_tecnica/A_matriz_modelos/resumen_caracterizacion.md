# Carpeta A: Matriz de Caracterización de Modelos Candidatos (Entregable E1)

Esta carpeta contiene la documentación técnica y analítica de los 12 modelos evaluados sistemáticamente conforme a la Actividad A1.1:
1. `matriz_modelos_final.xlsx`: Libro de trabajo en formato Excel institucional con 3 hojas:
   - `Matriz_12_Modelos`: Caracterización arquitectónica completa (capas, d_model, atención GQA, vocabulario, cuantización Q4_K_M, licencia, soporte de tool calling, ventanas de contexto nativa/configurada/usada y consumos medidos).
   - `Rubrica_Seleccion`: Ponderación multicriterio formal (Tool Calling 30%, Independencia 25%, Licencia 20%, VRAM 15%, Vocabulario 10%) con puntajes individuales y dictamen formal de selección.
   - `Telemetria_Hardware_Host`: Especificaciones físicas inmutables del host detectadas en tiempo real mediante `psutil` y WMI.

## Terna Seleccionada para el Benchmark:
- **`Qwen3-8B` (8.2B, Apache 2.0):** 9.30 / 10 pts. Razonamiento reflexivo `<thought>`, soporte nativo de llamadas a herramientas.
- **`GLM-4-9B-Chat` (9.0B, GLM-4 License):** 9.18 / 10 pts. Líder en function calling (81% Berkeley FC) y seguimiento de esquemas.
- **`Phi-4-mini-instruct` (3.8B, MIT):** 9.48 / 10 pts. Extremo ligero, licencia permisiva y alta eficiencia en edge.

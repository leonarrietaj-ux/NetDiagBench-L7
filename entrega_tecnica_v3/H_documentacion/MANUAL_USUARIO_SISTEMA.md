# NetDiagBench-L7 • Manual de Usuario y Guía Operativa
**Proyecto de Grado — Universidad de Pamplona**  
**Facultad de Ingenierías y Arquitectura — Departamento E.E.S.T.**  
**Autor:** Juan David León Arrieta (`juan.leon22@unipamplona.edu.co`)  
**Director:** Mg. Richard Eliseo Mendoza Gáfaro (`richard.mendoza@unipamplona.edu.co`)  
**Versión:** 1.0.0 | **Fecha:** Noviembre 2026 | **Entorno:** Local-First Web Dashboard

---

## 1. Guía de Inicio Rápido
1. Ejecute el script de inicio rápido:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\launch_demo.ps1
   ```
2. Abra su navegador web en `http://localhost:8000`.

---

## 2. Vistas Principales de la Aplicación
1. **Visor de Diagnóstico (Tecla 1):** Permite configurar escenario, modelo y semilla para ejecutar el diagnóstico interactivo en streaming con observabilidad en tiempo real y traza CoT paso a paso.
2. **Informe Comparativo OE4 (Tecla 2):** Matriz multidimensional con perfiles de modelo (NOC vs Recursos Acotados vs Triaje Rápido), scores compuestos y descomposiciones de latencia y telemetría de hardware.
3. **Análisis Correlacional SciPy (Tecla 3):** Pruebas de hipótesis no paramétricas Kruskal-Wallis, prueba de Friedman pareada en 54 bloques, correlación de Spearman, intervalos de confianza Bootstrap percentil al 95% y tamaños de efecto.
4. **Informe Consolidado HTML (Tecla 4):** Vista documental interactiva para consulta unificada de todos los entregables académicos.
5. **Suite de Observabilidad (Tecla 5):** Ejecución desatendida y secuencial de los 18 escenarios catalogados (100% en memoria RAM vía LangGraph MemorySaver).
6. **Validación Humana y Calibración Inter-Evaluador (Capa 8):** Módulo de auditoría ciega, exportación de kits de evaluación, captura de rúbricas (C1 a C6 y Suficiencia S) y cálculo de concordancia inter-evaluador (Kappa Cohen, ICC 2,1, Alfa Krippendorff).

---

## 3. Atajos de Teclado y Paleta de Comandos
- `Ctrl + K`: Abrir paleta de comandos rápida.
- `Ctrl + Enter`: Ejecutar diagnóstico del escenario activo.
- `1` a `6`: Conmutar instantáneamente entre vistas principales (incluyendo Validación Humana).
- Botón de Luna / Sol: Alternar entre Tema Oscuro y Tema Claro.

---

## 4. Exportación de Resultados
La barra flotante superior derecha permite exportar en:
- **Excel (.xlsx):** Libro multioja con fórmulas, formato condicional y gráficos.
- **PDF Institucional:** Reporte formal para sustentación y archivo académico.
- **JSON / CSV:** Archivos planos de datos para análisis externo en Python o R.

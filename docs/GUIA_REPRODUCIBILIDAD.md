# NetDiagBench-L7: Guía de Reproducibilidad y Manual de Operación

**Proyecto de Grado:** "Implementación de un benchmark reproducible para el diagnóstico de fallas en servicios de capa de aplicación sobre IP con modelos de lenguaje ligeros de ejecución local"  
**Universidad de Pamplona — Facultad de Ingenierías y Arquitectura**  
**Autor:** Juan David León Arrieta | **Director:** Mg. Richard Eliseo Mendoza Gáfaro  

Esta guía proporciona las instrucciones exhaustivas para que el jurado evaluador, directores o investigadores independientes puedan verificar y reproducir la totalidad de los experimentos, diagnósticos agénticos y matrices de evaluación del framework **NetDiagBench-L7**.

---

## 1. Requisitos del Entorno

- **Sistema Operativo:** Windows 10/11 (64-bit) o GNU/Linux (Ubuntu 22.04 / 24.04 LTS).
- **Python:** Versión ≥ 3.11 (validado en Python 3.14.4).
- **Memoria RAM:** Mínimo 8 GB (Recomendado 16 GB). Motor RAG de recuperación léxica acotada mediante BM25 (no vectorial, ≤ 0.05 MB RAM).
- **Aceleración Gráfica (Opcional):** Tarjeta gráfica NVIDIA (CUDA) o AMD (ROCm) con 8 GB VRAM. En ausencia de GPU dedicada o de servicio Ollama local, el framework conmuta automáticamente a su simulador determinista de alta fidelidad, garantizando reproducibilidad sin requerir descargas pesadas de pesos GGUF.

---

## 2. Instalación y Puesta en Marcha

Desde la raíz del repositorio (`benchapp-ip`):

```powershell
# 1. Crear el entorno virtual de Python
python -m venv .venv

# 2. Activar el entorno virtual
# En Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# En Linux / macOS Bash:
# source .venv/bin/activate

# 3. Instalar el paquete en modo editable y dependencias principales
pip install -e . --no-deps
pip install -r requirements.txt
pip install -e . --no-deps
```

---

## 3. Verificación Automatizada (Suite de Pruebas Pytest)

Para comprobar la integridad de las siete capas arquitectónicas y los contratos de datos:

```powershell
.venv\Scripts\pytest.exe -v tests/
```

**Resultado esperado:**
- 158 pruebas unitarias ejecutadas con **100% de éxito (158 passed)** (+ 2 pruebas de integración en vivo = 160 pruebas).
- Verificación de contratos, catálogo de 18 escenarios L7, minería Drain3, presupuesto RAG, orquestador de solo lectura, CLI, API web, análisis estadístico bivariado (Spearman/Pearson/Kruskal-Wallis/Bootstrap), exportador de Excel (.xlsx) multioja, generador de PDF (ReportLab) e integridad FAIR del dataset.

---

## 4. Manual de la Interfaz de Línea de Comandos (`benchapp`)

El comando `benchapp` expone 6 subcomandos alineados con los objetivos específicos de la tesis:

### 4.1. Listar el Catálogo de Escenarios L7
```powershell
.venv\Scripts\benchapp.exe list-scenarios
```
Despliega la tabla con los 18 escenarios clasificados por categoría (`DNS`, `HTTP_WEB`, `API_GATEWAY`, `TLS`), componente de red afectado y causa técnica esperada.

### 4.2. Listar la Terna de Modelos de Lenguaje
```powershell
.venv\Scripts\benchapp.exe list-models
```
Detalla la terna adoptada en el acta E1: `Qwen3-8B`, `GLM-4-9B-Chat` y `Phi-4-mini-instruct`, con su esquema de cuantización `Q4_K_M`, tamaño de contexto y requisitos de VRAM.

### 4.3. Consulta Semántica al Motor RAG Acotado
```powershell
.venv\Scripts\benchapp.exe rag-query "cadena de certificados TLS intermedia" --top-k 3
```
Realiza una búsqueda BM25 acotada sobre los RFCs normativos (RFC 1035, RFC 9110, RFC 8446) y los procedimientos operativos estándar (SOPs), mostrando la huella de memoria RAM utilizada (≤ 0.02 MB).

### 4.4. Ejecución de un Diagnóstico Agéntico Individual
```powershell
.venv\Scripts\benchapp.exe run-scenario TLS-CHN-01 --model qwen3-8b --seed 42
```
Ejecuta el ciclo de orquestación agéntico completo:
1. Ingesta de registros y telemetría sintética (Capa 1 y Capa 2).
2. Recuperación de fragmentos de norma (Capa 3).
3. Invocación de herramientas de solo lectura (`dig`, `curl`, `openssl`) por el agente (Capa 5).
4. Emisión del veredicto estructurado y telemetría de prellenado (TTFT) y decodificación (tok/s).
5. Generación de los artefactos `.json` y `.md` en la carpeta `data/runs/`.

### 4.5. Ejecución del Arnés de Benchmark Automatizado (OE4)
```powershell
# Modo rápido de verificación (1 repetición, 1 semilla = 54 corridas):
.venv\Scripts\benchapp.exe run-benchmark --quick

# Modo completo con protocolo de 3 semillas deterministas (162 corridas):
.venv\Scripts\benchapp.exe run-benchmark --seeds 42,1337,2026 --repetitions 1
```
Al finalizar, el arnés genera automáticamente:
- El dataset completo en formato tabular: `data/benchmark_results/resultados.csv`.
- El informe técnico comparativo con la matriz multidimensional y análisis de compromiso: `data/benchmark_results/resultados_resumen.md`.

### 4.6. Exportación de Datos a Excel (.xlsx) y Reportes a PDF
```powershell
# Exportar libro Excel multioja (10 hojas con formato y fórmulas):
.venv\Scripts\benchapp.exe export-excel

# Exportar informe consolidado unificado a PDF:
.venv\Scripts\benchapp.exe export-pdf --type all

# Exportar informe técnico comparativo OE4 a PDF:
.venv\Scripts\benchapp.exe export-pdf --type comparative

# Exportar análisis correlacional Tarea 4.1.2 a PDF:
.venv\Scripts\benchapp.exe export-pdf --type correlation
```

---

## 5. Lanzamiento del Dashboard Web Interactivo (Capa 6)

Para la sustentación en vivo ante el jurado calificador:

```powershell
.venv\Scripts\benchapp.exe serve-dashboard --host 127.0.0.1 --port 8000
```

Abra el navegador en `http://127.0.0.1:8000`:
- **Selector de Escenario:** Permite elegir cualquiera de los 18 escenarios y visualizar la ficha de Ground Truth en tiempo real.
- **Selector de Modelo:** Permite alternar entre Qwen3-8B, GLM-4-9B-Chat y Phi-4-mini-instruct.
- **Botón "Ejecutar Diagnóstico":** Dispara el ciclo en vivo y grafica las tarjetas de telemetría (TTFT, velocidad tok/s, VRAM pico y latencia total), el veredicto estructurado, la traza de herramientas de red y los fragmentos RAG recuperados.
- **Botón "Ver Informe Benchmark (OE4)":** Despliega el informe comparativo consolidado con la matriz multidimensional de las 162 corridas directamente en el navegador.

---

## 6. Estructura de Salidas y Almacenamiento

- `data/runs/`: Contratos de diagnóstico emitidos en formato JSON y Markdown por cada escenario ejecutado.
- `data/benchmark_results/resultados.csv`: Registro granular de cada corrida con 27 columnas estandarizadas de datos y trazabilidad experimental (incluyendo `execution_mode` ['emulado' o 'sintetico_determinista'], `modelo_version`, `ollama_version`, `semilla`, `timestamp`, exactitud, TTFT, tok/s, VRAM [Declarada/Estimada], energía en kWh, emisiones en kg de CO2 y Puntaje de Coincidencia Parcial).
- `data/benchmark_results/resultados_resumen.md`: Informe final consolidado que sustenta las conclusiones del Objetivo Específico 4.

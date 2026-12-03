@echo off
REM ==============================================================================
REM ÍNDICE DE CONTENIDO — scripts/launch_demo.bat
REM Descripción: Lanzador rápido Windows Batch (.bat) del tablero web de demostración.
REM ------------------------------------------------------------------------------
REM 1. Directiva de supresión de eco (@echo off) [L1-L1]
REM 2. Encabezado descriptivo del lanzador [L14-L18]
REM 3. Título de consola y validación de entorno .venv [L20-L31]
REM 4. Paso [1/3]: Diagnóstico de pre-vuelo (CLI doctor) [L33-L34]
REM 5. Paso [2/3]: Apertura de navegador en localhost:8000 [L36-L38]
REM 6. Paso [3/3]: Arranque del servidor FastAPI [L40-L42]
REM ==============================================================================

title NetDiagBench-L7 - Demostración en Vivo
echo ============================================================================
echo   Iniciando NetDiagBench-L7 Dashboard (Universidad de Pamplona)
echo ============================================================================
echo.

IF NOT EXIST ".venv\Scripts\python.exe" (
    echo [ERROR] No se detecto el entorno virtual .venv.
    echo Por favor ejecute: python -m venv .venv ^&^& pip install -e .
    pause
    exit /b 1
)

echo [1/3] Ejecutando diagnostico de pre-vuelo (Doctor)...
.venv\Scripts\python.exe -m src.layer6_interface.cli doctor

echo.
echo [2/3] Abriendo navegador predeterminado en http://localhost:8000...
start http://localhost:8000

echo.
echo [3/3] Iniciando servidor web interactivo FastAPI (Presione Ctrl+C para detener)...
.venv\Scripts\python.exe -m src.layer6_interface.cli serve-dashboard --host 127.0.0.1 --port 8000

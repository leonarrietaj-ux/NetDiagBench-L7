@echo off
REM ==============================================================================
REM ÍNDICE DE CONTENIDO — scripts/setup_env.bat
REM Descripción: Inicialización automática del entorno virtual .venv e instalación de dependencias.
REM ------------------------------------------------------------------------------
REM 1. Directiva de supresión de eco (@echo off) [L1-L1]
REM 2. Banner inicial y creación del entorno virtual .venv [L12-L20]
REM 3. Activación de .venv, actualización de pip e instalación de dependencias [L22-L27]
REM 4. Mensaje final de confirmación [L29-L32]
REM ==============================================================================

echo ========================================================
echo NetDiagBench-L7: Inicializando entorno virtual Python
echo ========================================================

python -m venv .venv
if %errorlevel% neq 0 (
    echo [ERROR] No se pudo crear el entorno virtual. Verifica la instalacion de Python.
    exit /b %errorlevel%
)

call .venv\Scripts\activate.bat
echo [INFO] Actualizando pip...
python -m pip install --upgrade pip

echo [INFO] Instalando dependencias de NetDiagBench-L7...
pip install -r requirements.txt

echo ========================================================
echo [OK] Entorno configurado correctamente en .venv
echo Ejecuta '.venv\Scripts\activate.bat' para activarlo.
echo ========================================================

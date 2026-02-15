@echo off
REM ============================================================
REM  Investment Tracker - Script de compilacion a .exe
REM  Ejecutar en Windows con Python 3.10+ instalado
REM ============================================================

echo.
echo  Investment Tracker - Generador de .exe
echo  =======================================
echo.

REM Verificar que Python este instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en el PATH.
    echo Descargalo de https://www.python.org/downloads/
    echo Asegurate de marcar "Add Python to PATH" durante la instalacion.
    pause
    exit /b 1
)

echo [1/3] Instalando dependencias...
pip install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [ERROR] Fallo al instalar dependencias.
    pause
    exit /b 1
)

echo.
echo [2/3] Compilando ejecutable...
pyinstaller InvestmentTracker.spec --clean -y
if errorlevel 1 (
    echo [ERROR] Fallo la compilacion.
    pause
    exit /b 1
)

echo.
echo [3/3] Listo!
echo.
echo  El ejecutable se genero en:
echo    dist\InvestmentTracker.exe
echo.
echo  Podes copiar ese archivo a cualquier PC con Windows
echo  y ejecutarlo sin necesidad de instalar Python.
echo.
pause

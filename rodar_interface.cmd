@echo off
REM ============================================================
REM  Abre o Painel de Preparacao (interface grafica).
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo O ambiente virtual nao foi encontrado.
    echo Rode primeiro o arquivo:  instalar.cmd
    echo.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" app.py

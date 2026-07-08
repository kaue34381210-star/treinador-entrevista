@echo off
REM ============================================================
REM  Roda o Treinador de Entrevista usando o ambiente virtual.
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

".venv\Scripts\python.exe" main.py
echo.
pause

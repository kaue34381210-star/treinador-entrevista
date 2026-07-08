@echo off
REM ============================================================
REM  Instalador do Treinador de Entrevista (Windows)
REM  Verifica o Python, cria o ambiente virtual, instala as
REM  dependencias e prepara o arquivo .env.
REM ============================================================
chcp 65001 >nul
setlocal

REM Vai para a pasta onde este .cmd esta (a raiz do projeto)
cd /d "%~dp0"

echo ============================================================
echo   Instalador - Treinador de Entrevista
echo ============================================================
echo.

REM ---- 1. Verificar se o Python existe ----
set "PY=python"
where python >nul 2>&1
if errorlevel 1 (
    where py >nul 2>&1
    if errorlevel 1 goto :sem_python
    set "PY=py"
)

echo [1/4] Python encontrado:
%PY% --version
echo.

REM ---- 2. Criar o ambiente virtual (.venv) ----
if exist ".venv\Scripts\python.exe" (
    echo [2/4] Ambiente virtual ja existe, pulando.
) else (
    echo [2/4] Criando ambiente virtual .venv ...
    %PY% -m venv .venv
    if errorlevel 1 goto :erro_venv
)
echo.

REM ---- 3. Instalar as dependencias ----
echo [3/4] Instalando dependencias ...
call ".venv\Scripts\python.exe" -m pip install --upgrade pip
call ".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :erro_pip
echo.

REM ---- 4. Preparar o arquivo .env ----
if exist ".env" (
    echo [4/4] Arquivo .env ja existe, mantendo o seu.
) else (
    copy ".env.example" ".env" >nul
    echo [4/4] Arquivo .env criado.
    echo.
    echo   >>> ABRA o arquivo .env e coloque sua GEMINI_API_KEY antes de rodar.
    echo   Vou abrir ele agora no Bloco de Notas...
    timeout /t 2 >nul
    start notepad ".env"
)
echo.

echo ============================================================
echo   Instalacao concluida!
echo.
echo   Recomendado (interface grafica):  rodar_interface.cmd
echo   Versao de terminal (opcional):    rodar.cmd
echo ============================================================
echo.
pause
exit /b 0

:sem_python
echo.
echo [ERRO] Python nao foi encontrado no seu computador.
echo.
echo Instale o Python primeiro:
echo   - Loja da Microsoft: procure por "Python 3.12"
echo   - Ou baixe em: https://www.python.org/downloads/
echo     (IMPORTANTE: marque "Add Python to PATH" na instalacao)
echo.
echo Depois de instalar, rode este arquivo de novo.
echo.
pause
exit /b 1

:erro_venv
echo.
echo [ERRO] Nao foi possivel criar o ambiente virtual.
echo.
pause
exit /b 1

:erro_pip
echo.
echo [ERRO] Falha ao instalar as dependencias.
echo Verifique sua conexao com a internet e tente de novo.
echo.
pause
exit /b 1

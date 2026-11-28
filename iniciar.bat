@echo off
setlocal
cd /d "%~dp0"
set "AGENTE_PYTHON=%CD%\.venv\Scripts\python.exe"
if not defined API_ESTOQUE_DIR set "API_ESTOQUE_DIR=%CD%\..\api-estoque"
set "ESTOQUE_PYTHON=%API_ESTOQUE_DIR%\.venv\Scripts\python.exe"

if not exist "%AGENTE_PYTHON%" (
    echo Ambiente virtual do agente ausente. Consulte o README.
    goto :falha
)
where docker >nul 2>&1
if errorlevel 1 (
    echo Docker Desktop nao encontrado.
    goto :falha
)

docker info >nul 2>&1
if errorlevel 1 (
    echo Iniciando Docker Desktop...
    docker desktop start
    if errorlevel 1 goto :falha
)
docker container inspect n8n >nul 2>&1
if errorlevel 1 (
    docker run -d --name n8n -p 127.0.0.1:5678:5678 -e GENERIC_TIMEZONE=America/Sao_Paulo -e TZ=America/Sao_Paulo -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n:2.44.6
) else (
    docker start n8n
)
if errorlevel 1 goto :falha
call :aguardar "http://127.0.0.1:5678/healthz" n8n 30
if errorlevel 1 goto :falha

call :responde "http://127.0.0.1:8000/openapi.json"
if errorlevel 1 (
    if not exist "%ESTOQUE_PYTHON%" (
        echo Ambiente virtual da API de estoque ausente em "%API_ESTOQUE_DIR%".
        goto :falha
    )
    start "API de estoque" /d "%API_ESTOQUE_DIR%" "%ESTOQUE_PYTHON%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
    call :aguardar "http://127.0.0.1:8000/openapi.json" "API de estoque" 20
    if errorlevel 1 goto :falha
)

call :responde "http://127.0.0.1:8001/openapi.json"
if errorlevel 1 (
    echo Se solicitado, informe a chave da OpenAI na janela API do agente.
    start "API do agente" powershell.exe -NoProfile -Command "if (-not $env:OPENAI_API_KEY) { $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Chave da API da OpenAI' -AsSecureString)).Password.Trim() }; if (-not $env:OPENAI_API_KEY) { Write-Host 'Chave ausente'; exit 1 }; & $env:AGENTE_PYTHON -m uvicorn api_agente:app --host 0.0.0.0 --port 8001"
    call :aguardar "http://127.0.0.1:8001/openapi.json" "API do agente" 60
    if errorlevel 1 goto :falha
)

call :responde "http://127.0.0.1:8002/status"
if errorlevel 1 (
    start "Chat de estoque" "%AGENTE_PYTHON%" frontend.py
    call :aguardar "http://127.0.0.1:8002/status" "chat de estoque" 20
    if errorlevel 1 goto :falha
)
echo Chat: http://127.0.0.1:8002
echo n8n:  http://127.0.0.1:5678
if not defined INICIAR_SEM_NAVEGADOR (
    start "" "http://127.0.0.1:8002"
    start "" "http://127.0.0.1:5678"
)
exit /b 0

:aguardar
for /l %%i in (1,1,%~3) do (
    call :responde "%~1"
    if not errorlevel 1 exit /b 0
    ping -n 2 127.0.0.1 >nul
)
echo %~2 nao respondeu em %~1.
exit /b 1

:responde
curl.exe --noproxy "*" --fail --silent --max-time 2 "%~1" >nul 2>&1
exit /b %errorlevel%

:falha
echo Falha na inicializacao. Confira as mensagens acima e nas janelas dos servicos.
if not defined INICIAR_SEM_NAVEGADOR pause
exit /b 1

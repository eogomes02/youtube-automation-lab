@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title ODDVERSE V3 - Um clique: instalar, narrar e renderizar
 echo ======================================================
 echo    ODDVERSE V3 - NOVO VIDEO COM SOM E 60s+
 echo ======================================================
 echo.
where ffmpeg >nul 2>&1
if errorlevel 1 (echo ERRO: FFmpeg nao encontrado. Use PowerShell como explicado no LEIA_PRIMEIRO. & goto :erro)
where ffprobe >nul 2>&1
if errorlevel 1 (echo ERRO: FFprobe nao encontrado. Instale FFmpeg completo. & goto :erro)
if not exist ".venv\Scripts\python.exe" (
 echo Etapa 1 de 4 - Criando ambiente Python...
 py -3.11 -m venv .venv
 if errorlevel 1 py -3.12 -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (echo ERRO: instale Python 3.11 ou 3.12 x64 com launcher py. & goto :erro)
if not exist ".venv\oddverse_deps_v3.ok" (
 echo Etapa 2 de 4 - Instalando dependencias (primeira vez)...
 .venv\Scripts\python.exe -m pip install --upgrade pip
 if errorlevel 1 goto :erro
 .venv\Scripts\python.exe -m pip install -r requirements.txt
 if errorlevel 1 goto :erro
 echo ready> ".venv\oddverse_deps_v3.ok"
) else (
 echo Dependencias ja instaladas.
)
echo Etapa 3 de 4 - Validando o audio Kokoro...
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\saida\TESTE_NARRACAO_KOKORO.wav" --voz af_heart --apenas-voz
if errorlevel 1 goto :erro
echo Etapa 4 de 4 - Renderizando o video em 1080x1920, 30fps...
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\saida\EP01_TERRA_PAROU_80S.mp4" --voz af_heart
if errorlevel 1 goto :erro
echo.
echo ======================================================
echo    CONCLUIDO - ARQUIVO GERADO E AUDIO VERIFICADO
 echo ======================================================
echo VIDEO: ..\saida\EP01_TERRA_PAROU_80S.mp4
echo NARRACAO SEPARADA: ..\saida\NARRACAO_KOKORO.wav
echo Nao publique sem ouvir e conferir o video.
start "" explorer.exe "..\saida"
pause
exit /b 0
:erro
echo.
echo FALHA: A GERACAO FOI INTERROMPIDA. Nao publique arquivos antigos.
echo Envie a tela de erro para correcao.
pause
exit /b 1


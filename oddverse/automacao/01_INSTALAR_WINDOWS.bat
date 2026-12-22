@echo off
setlocal
cd /d "%~dp0"
title ODDVERSE V3 - Instalacao
chcp 65001 >nul
echo ======================================================
echo   ODDVERSE V3 - instalando ferramentas IA
 echo ======================================================
where ffmpeg >nul 2>&1
if errorlevel 1 (
  echo ERRO: FFmpeg nao encontrado. No PowerShell execute:
  echo winget install --id Gyan.FFmpeg -e
  pause
  exit /b 1
)
where ffprobe >nul 2>&1
if errorlevel 1 (echo ERRO: ffprobe nao encontrado. & pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv
  if errorlevel 1 py -3.12 -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo ERRO: instale Python 3.11 ou 3.12 x64, incluindo py launcher.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 (echo ERRO na atualizacao do pip. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (echo ERRO instalando pacotes Python. & pause & exit /b 1)
echo.
echo INSTALACAO OK. Rode 02_TESTAR_NARRACAO_WINDOWS.bat.
pause


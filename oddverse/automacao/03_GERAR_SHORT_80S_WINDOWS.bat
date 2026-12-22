@echo off
setlocal
cd /d "%~dp0"
title ODDVERSE V3 - Render principal 30fps
if not exist ".venv\Scripts\python.exe" (echo Rode 01_INSTALAR_WINDOWS.bat antes. & pause & exit /b 1)
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\saida\EP01_TERRA_PAROU_80S.mp4" --voz af_heart
if errorlevel 1 (
  echo.
  echo ERRO: O VIDEO NAO PASSOU NA VERIFICACAO. Envie o erro exibido.
) else (
  echo.
  echo VIDEO VALIDADO COM AUDIO:
  echo ..\saida\EP01_TERRA_PAROU_80S.mp4
  echo WAV APENAS VOZ: ..\saida\NARRACAO_KOKORO.wav
)
pause


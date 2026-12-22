@echo off
setlocal
cd /d "%~dp0"
title ODDVERSE V3 - Testar voz Kokoro
if not exist ".venv\Scripts\python.exe" (echo Rode 01_INSTALAR_WINDOWS.bat antes. & pause & exit /b 1)
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\saida\TESTE_NARRACAO_KOKORO.wav" --voz af_heart --apenas-voz
if errorlevel 1 (
  echo.
  echo ERRO: A VOZ NAO FOI GERADA. Nao gere o video ate corrigir.
  echo Instale eSpeak NG se necessario: winget install --id eSpeak-NG.eSpeak-NG -e
) else (
  echo.
  echo A VOZ ESTA EM ..\saida\TESTE_NARRACAO_KOKORO.wav
  echo ABRA O WAV E CONFIRA SE A NARRACAO ESTA AUDIVEL.
)
pause


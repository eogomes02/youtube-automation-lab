@echo off
setlocal
cd /d "%~dp0"
title ODDVERSE V3 - Versao voz masculina
if not exist ".venv\Scripts\python.exe" (echo Rode 01_INSTALAR_WINDOWS.bat antes. & pause & exit /b 1)
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\saida\EP01_TERRA_PAROU_MASCULINO.mp4" --voz am_michael
if errorlevel 1 (echo ERRO no video masculino.) else (echo VIDEO MASCULINO GERADO E VALIDADO.)
pause


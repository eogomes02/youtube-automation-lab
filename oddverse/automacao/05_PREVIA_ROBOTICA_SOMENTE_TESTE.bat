@echo off
setlocal
cd /d "%~dp0"
title ODDVERSE V3 - DEMO com voz robo (NAO PUBLICAR)
if not exist ".venv\Scripts\python.exe" (echo Rode 01_INSTALAR_WINDOWS.bat antes. & pause & exit /b 1)
.venv\Scripts\python.exe motor.py --episodio "..\episodios\01_TERRA_PAROU_80S.json" --saida "..\previews\DEMO_COM_VOZ_ROBO_NAO_PUBLICAR.mp4" --preview --teste
pause


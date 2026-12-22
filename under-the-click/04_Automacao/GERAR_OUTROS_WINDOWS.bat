@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Execute INICIAR_WINDOWS.bat primeiro.
 pause
 exit /b 1
)
.venv\Scripts\python.exe render.py --episode "..\02_Roteiros\SHORT_02.json" --tts kokoro --output "..\06_Previews\SHORT_02_FINAL.mp4"
.venv\Scripts\python.exe render.py --episode "..\02_Roteiros\SHORT_03.json" --tts kokoro --output "..\06_Previews\SHORT_03_FINAL.mp4"
.venv\Scripts\python.exe render.py --episode "..\02_Roteiros\LONG_01.json" --tts kokoro --output "..\06_Previews\LONG_01_FINAL.mp4"
pause


@echo off
setlocal
cd /d "%~dp0"
echo.
echo ==================================================
echo   UNDER THE CLICK - MOTOR DE VIDEOS 100%% IA
echo ==================================================
echo.
where ffmpeg >nul 2>&1
if errorlevel 1 (
 echo ERRO: FFmpeg nao encontrado. Instale com:
 echo winget install --id Gyan.FFmpeg -e
 echo Feche e abra este arquivo novamente apos instalar.
 pause
 exit /b 1
)
if not exist .venv (
 py -3.11 -m venv .venv 2>nul
 if errorlevel 1 py -3 -m venv .venv
)
if not exist .venv\Scripts\python.exe (
 echo ERRO: Instale Python 3.11 com opcao Add to PATH.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
 echo ERRO: Falha ao instalar dependencias. Verifique internet e Python.
 pause
 exit /b 1
)
.venv\Scripts\python.exe render.py --episode "..\02_Roteiros\SHORT_01.json" --tts kokoro --output "..\06_Previews\SHORT_01_FINAL.mp4"
if errorlevel 1 echo Ocorreu erro. Leia acima. No Windows pode ser preciso instalar eSpeak NG se o Kokoro solicitar.
pause


@echo off
REM ============================================================
REM  Clandestino 1920 - video de vertido a partir de 3 fotogramas
REM  Uso:  hacer_vertido.cmd "Dry Martini"
REM ============================================================
setlocal
cd /d "%~dp0"

if "%~1"=="" (
  echo Uso: hacer_vertido.cmd "Dry Martini"
  exit /b 1
)

set "NODE=C:\Program Files\WindowsApps\NousResearch.HermesBundled_2026.6864.2132.0_x64__e60prshbsznhj\app\resources\agent-payload\tools\node-26.7.0-win32-x64\node.exe"
set "CHROME=C:\Program Files\Google\Chrome\Application\chrome.exe"
set "NOMBRE=%~1"

echo.
echo  1/2  Generando los tres fotogramas (Gemini)...
".venv\Scripts\python.exe" video_agent.py --escena "%NOMBRE%" --solo-props
if errorlevel 1 goto :error

set "SLUG=%NOMBRE: =_%"
echo  2/2  Montando el video con Remotion...
cd video
"%NODE%" node_modules\@remotion\cli\remotion-cli.js render src\index.ts Vertido "..\videos\vertido_%SLUG%.mp4" --props=props_vertido.json --codec=h264 --concurrency=2 --browser-executable="%CHROME%" --log=error
if errorlevel 1 goto :error

cd ..
echo.
echo  Listo:  videos\vertido_%SLUG%.mp4
exit /b 0

:error
echo.
echo  Ha fallado. Revisa el mensaje de arriba.
exit /b 1

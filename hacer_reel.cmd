@echo off
REM ============================================================
REM  Clandestino 1920 - montar el reel de un carrusel (Remotion)
REM  Uso:  hacer_reel.cmd carruseles\margarita_20261128-105523
REM ============================================================
setlocal
cd /d "%~dp0"

if "%~1"=="" (
  echo Uso: hacer_reel.cmd carruseles\NOMBRE_DE_LA_CARPETA
  exit /b 1
)

set "NODE=C:\Program Files\WindowsApps\NousResearch.HermesBundled_2026.6864.2132.0_x64__e60prshbsznhj\app\resources\agent-payload\tools\node-26.7.0-win32-x64\node.exe"
set "CHROME=C:\Program Files\Google\Chrome\Application\chrome.exe"
set "CARPETA=%~1"
set "SALIDA=videos\reel_%~nx1.mp4"

echo.
echo  1/2  Preparando los datos del carrusel...
".venv\Scripts\python.exe" video_agent.py "%CARPETA%" --solo-props
if errorlevel 1 goto :error

echo  2/2  Montando el video con Remotion...
cd video
"%NODE%" node_modules\@remotion\cli\remotion-cli.js render src\index.ts Reel "..\%SALIDA%" --props=props.json --codec=h264 --concurrency=2 --browser-executable="%CHROME%" --log=error
if errorlevel 1 goto :error

cd ..
echo.
echo  Listo:  %SALIDA%
exit /b 0

:error
echo.
echo  Ha fallado. Revisa el mensaje de arriba.
exit /b 1

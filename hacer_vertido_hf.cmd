@echo off
REM ============================================================
REM  Clandestino 1920 - el mismo vertido, renderizado con HyperFrames
REM  Uso:  hacer_vertido_hf.cmd
REM  (usa los fotogramas de videos\escenas\dry_martini)
REM ============================================================
setlocal
cd /d "%~dp0"

if not exist "videos\escenas\dry_martini\kf_01.jpg" (
  echo Primero genera los fotogramas:
  echo    hacer_vertido.cmd "Dry Martini"
  exit /b 1
)

copy /y "videos\escenas\dry_martini\kf_01.jpg" "hf\vertido\assets\kf_01.jpg" >nul
copy /y "videos\escenas\dry_martini\kf_02.jpg" "hf\vertido\assets\kf_02.jpg" >nul
copy /y "videos\escenas\dry_martini\kf_03.jpg" "hf\vertido\assets\kf_03.jpg" >nul

cd hf\vertido
"C:\Program Files\WindowsApps\NousResearch.HermesBundled_2026.6864.2132.0_x64__e60prshbsznhj\app\resources\agent-payload\tools\node-26.7.0-win32-x64\node.exe" ..\node_modules\hyperframes\bin\hyperframes.mjs render
if errorlevel 1 goto :error

echo.
echo  Listo. El MP4 esta en hf\vertido\renders\
exit /b 0

:error
echo.
echo  Ha fallado.
exit /b 1

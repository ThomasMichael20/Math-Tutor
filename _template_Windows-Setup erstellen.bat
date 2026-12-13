@echo off
setlocal
REM Baut die EXE (PyInstaller) und danach das Windows-Setup (Inno Setup) nach dist\.
REM Version: Umgebungsvariable APP_VERSION, sonst Argument 1, sonst Abfrage (wird nie erfunden).
cd /d "%~dp0"

if "%APP_VERSION%"=="" set "APP_VERSION=%~1"
if "%APP_VERSION%"=="" set /p APP_VERSION="Version fuer das Setup (z. B. 1.2.3): "
if "%APP_VERSION%"=="" (
    echo [FEHLER] Keine Version angegeben.
    pause
    exit /b 1
)

echo [SETUP] Baue EXE und Setup, Version %APP_VERSION% ...
python build.py --package
if errorlevel 1 (
    echo [FEHLER] Build fehlgeschlagen.
    pause
    exit /b 1
)

echo.
echo [FERTIG] Ergebnis in %~dp0dist
dir /b "%~dp0dist\*.exe"
pause

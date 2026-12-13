@echo off
setlocal
REM ============================================================
REM  Windows-Setup erstellen.bat - Mathe-Tutor
REM
REM  Baut in einem Durchgang:
REM    1. dist\Mathe_Tutor.exe          (PyInstaller, eine Datei, GUI)
REM    2. dist\Mathe_Tutor_Setup.exe    (Inno Setup via ISCC.exe)
REM  -> Setup liegt am Ende in dist\ (wie gewuenscht)
REM
REM  Version: Umgebungsvariable APP_VERSION, sonst Argument 1,
REM  sonst interaktive Abfrage (wird nie erfunden, REGEL 6).
REM ============================================================
cd /d "%~dp0"

if "%APP_VERSION%"=="" set "APP_VERSION=%~1"
if "%APP_VERSION%"=="" set /p APP_VERSION="Version fuer das Setup (z. B. 1.2.3): "
if "%APP_VERSION%"=="" (
    echo [FEHLER] Keine Version angegeben.
    pause
    exit /b 1
)

echo [SETUP] Version %APP_VERSION% - baue EXE und Setup ...
echo.

REM --- 1. EXE bauen (PyInstaller) ---
echo [1/2] PyInstaller: dist\Mathe_Tutor.exe
pyinstaller --noconfirm --clean --onefile --windowed --name Mathe_Tutor ^
    --hidden-import PySide6.QtCore ^
    --hidden-import PySide6.QtGui ^
    --hidden-import PySide6.QtWidgets ^
    --hidden-import matplotlib.backends.backend_qtagg ^
    --add-data "data;data" ^
    main.py
if errorlevel 1 (
    echo [FEHLER] EXE-Build fehlgeschlagen.
    pause
    exit /b 1
)
echo.

REM --- 2. Inno Setup kompilieren -> dist\Mathe_Tutor_Setup.exe ---
echo [2/2] Inno Setup: dist\Mathe_Tutor_Setup.exe
set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
    echo [FEHLER] ISCC.exe nicht gefunden - Inno Setup nicht installiert.
    pause
    exit /b 1
)

"%ISCC%" /DAppVersion=%APP_VERSION% /F"Mathe_Tutor_Setup_%APP_VERSION%" inno_setup.iss
if errorlevel 1 (
    echo [FEHLER] Setup-Build fehlgeschlagen.
    pause
    exit /b 1
)

echo.
echo [FERTIG] Setup liegt in %~dp0dist:
dir /b "%~dp0dist\*.exe"
pause

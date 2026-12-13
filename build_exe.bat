@echo off
REM Baut die Windows-EXE mit PyInstaller (eine Datei, GUI, ohne Konsole),
REM danach automatisch das Inno-Setup-Installationsprogramm.
REM Ergebnis: dist\Mathe_Tutor.exe und dist-installer\Mathe_Tutor_Setup.exe

pyinstaller --noconfirm --clean --onefile --windowed --name Mathe_Tutor ^
    --hidden-import PySide6.QtCore ^
    --hidden-import PySide6.QtGui ^
    --hidden-import PySide6.QtWidgets ^
    --hidden-import matplotlib.backends.backend_qtagg ^
    --add-data "data;data" ^
    main.py

if errorlevel 1 (
    echo EXE-BUILD FEHLGESCHLAGEN
    pause
    exit /b 1
)

echo.
echo Fertig: dist\Mathe_Tutor.exe
echo.

REM --- Inno Setup: Setup kompilieren ---
set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"

if not exist "%ISCC%" (
    echo ISCC.exe nicht gefunden (Inno Setup nicht installiert) - Setup wird uebersprungen.
    pause
    exit /b 0
)

"%ISCC%" inno_setup.iss
if errorlevel 1 (
    echo SETUP-BUILD FEHLGESCHLAGEN
    pause
    exit /b 1
)

echo.
echo Fertig: dist-installer\Mathe_Tutor_Setup.exe
pause

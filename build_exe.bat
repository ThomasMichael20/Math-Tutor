@echo off
REM Baut die Windows-EXE mit PyInstaller (ein Datei, GUI, ohne Konsole).
REM Ergebnis: dist\Mathe_Tutor.exe
REM Danach mit Inno Setup verteilen (siehe inno_setup.iss).

pyinstaller --noconfirm --clean --onefile --windowed --name Mathe_Tutor ^
    --hidden-import PySide6.QtCore ^
    --hidden-import PySide6.QtGui ^
    --hidden-import PySide6.QtWidgets ^
    --hidden-import matplotlib.backends.backend_qtagg ^
    main.py

if errorlevel 1 (
    echo BUILD FEHLGESCHLAGEN
    pause
    exit /b 1
)

echo.
echo Fertig: dist\Mathe_Tutor.exe
pause

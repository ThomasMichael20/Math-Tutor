; Inno Setup 7 Skript für Mathe-Tutor
; Voraussetzung: PyInstaller zuerst ausführen -> dist\Mathe_Tutor.exe
; Kompilieren: "Windows-Setup erstellen.bat" (ruft ISCC.exe mit /DAppVersion auf)
;   oder manuell: ISCC.exe /DAppVersion=1.0.0 /FMathe_Tutor_Setup inno_setup.iss
; Output landet in dist\ (OutputDir=dist im Skript)
; Achtung: data\ (exercises.json + seed_chats.json) muss mit in die EXE — siehe
;   Windows-Setup erstellen.bat (--add-data "data;data")

#define AppName "Mathe-Tutor"
#define AppExe "Mathe_Tutor.exe"
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{7A3E2B1C-9F4D-4E6A-B5C8-1D2E3F4A5B6C}
AppName={#AppName}
AppVersion={#AppVersion}
; Installation ins normale Programmverzeichnis (wie andere Programme):
; 64-Bit -> C:\Program Files\Mathe-Tutor. Dafür Admin-Rechte nötig.
DefaultDirName={commonpf64}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=dist
OutputBaseFilename=Mathe_Tutor_Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
; Admin-Rechte: Standard-Installationsordner C:\Program Files (nicht AppData)
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64os
ArchitecturesAllowed=x64compatible

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Verknüpfung auf dem Desktop"; GroupDescription: "Zusätzliche Verknüpfungen:"

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Mathe-Tutor"; Filename: "{app}\{#AppExe}"
Name: "{group}\Deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Mathe-Tutor"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Mathe-Tutor jetzt starten"; Flags: nowait postinstall skipifsilent
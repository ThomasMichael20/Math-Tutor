; Inno Setup Skript für Mathe_Tutor
; Voraussetzung: build_exe.bat zuerst ausführen -> dist\Mathe_Tutor.exe
; Kompilieren mit: ISCC.exe inno_setup.iss  (Output: dist-installer\)

#define AppName "Mathe-Tutor"
#define AppExe "Mathe_Tutor.exe"

[Setup]
AppId={{7A3E2B1C-9F4D-4E6A-B5C8-1D2E3F4A5B6C}
AppName={#AppName}
AppVersion=1.0.0
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=dist-installer
OutputBaseFilename=Mathe_Tutor_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64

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

#define MyAppName "Bird Monitor"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "Wise Technology"
#define MyAppExeName "BirdMonitor.exe"

[Setup]
AppId={{2A912DC0-1C0E-4D45-B7BE-B90D5A3A6D4E}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Bird Monitor
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\dist-installer
OutputBaseFilename=BirdMonitor-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Files]
Source: "..\dist\BirdMonitor\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Utworz skrot na pulpicie"; GroupDescription: "Dodatkowe ikony:"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Uruchom Bird Monitor"; Flags: nowait postinstall skipifsilent

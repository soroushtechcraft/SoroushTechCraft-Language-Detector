#define AppName "SoroushTechCraft Language Detector"
#define AppVersion "0.4.0"
#define AppPublisher "SoroushTechCraft"
#define AppExeName "SoroushTechCraft-Language-Detector.exe"

[Setup]
AppId={{D8C19F7D-4F91-4E3D-96C3-42A4F8B99107}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\SoroushTechCraft\Language Detector
DefaultGroupName={#AppName}
OutputDir=dist
OutputBaseFilename=SoroushTechCraft-Language-Detector-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExeName}

[Files]
Source: "..\..\dist\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName}"; Flags: postinstall nowait skipifsilent

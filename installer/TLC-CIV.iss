#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#define MyAppName "TLC-CIV"
#define MyAppExeName "TLC-CIV.exe"

[Setup]
AppId={{39D58F32-03A6-415B-B872-26249A5B1E98}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=TLC Software
AppPublisherURL=https://tlc-software.netlify.app/
AppSupportURL=https://github.com/tiago-lcustodio/TLC-CIV
DefaultDirName={localappdata}\Programs\TLC-CIV
DefaultGroupName=TLC-CIV
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist-installer
OutputBaseFilename=TLC-CIV-Setup-{#MyAppVersion}-x64
SetupIconFile=..\build\game.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[Files]
Source: "..\dist\TLC-CIV\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\TLC-CIV"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\TLC-CIV"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,TLC-CIV}"; Flags: nowait postinstall skipifsilent

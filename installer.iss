[Setup]
AppName=Claviger
AppVersion=0.2.1
DefaultDirName={autopf}\Claviger
DefaultGroupName=Claviger
OutputBaseFilename=Claviger-Setup
SetupIconFile=claviger.ico
UninstallDisplayIcon={app}\Claviger.exe

[Languages]
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "dist\Claviger\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{group}\Claviger"; Filename: "{app}\Claviger.exe"

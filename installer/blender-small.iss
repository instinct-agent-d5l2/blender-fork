; Reproducible per-user installer. Keep Blender's full runtime intact.
#ifndef SourceRoot
  #error SourceRoot must point to the full installed runtime directory
#endif
#ifndef OutputRoot
  #define OutputRoot "."
#endif
[Setup]
AppId={{9078E449-224D-4AF0-93D1-41D622B7E50B}
AppName=Blender
AppVersion=4.2.23
AppVerName=Blender 4.2.23 - Animation and Cinematics
DefaultDirName={localappdata}\Programs\Blender Animation Cinematics
DefaultGroupName=Blender Animation Cinematics
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMADictionarySize=262144
LZMANumBlockThreads=2
OutputDir={#OutputRoot}
OutputBaseFilename=blender-animation-cinematics-4.2.23-setup
UninstallDisplayIcon={app}\blender.exe
WizardStyle=modern
CloseApplications=no
RestartApplications=no
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "{#SourceRoot}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Blender"; Filename: "{app}\blender.exe"
Name: "{autodesktop}\Blender"; Filename: "{app}\blender.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\blender.exe"; Description: "Start Blender"; Flags: nowait postinstall skipifsilent

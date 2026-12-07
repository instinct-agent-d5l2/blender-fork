; Alternate installer for measured comparison, not a release.
Unicode true
!include "MUI2.nsh"
!ifndef SourceRoot
  !error "SourceRoot must point to the full installed runtime"
!endif
!ifndef OutputRoot
  !define OutputRoot "."
!endif
!ifndef ManifestPath
  !error "ManifestPath must point to the generated exact-file uninstall list"
!endif
Name "Blender Animation and Cinematics"
OutFile "${OutputRoot}\blender-animation-cinematics-4.2.23-nsis-setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Blender Animation Cinematics NSIS"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
ShowInstDetails show
ShowUninstDetails show
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Section "Blender (required)" Main
  SectionIn RO
  SetOutPath "$INSTDIR"
  File /r "${SourceRoot}\*"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Blender Animation Cinematics NSIS"
  CreateShortcut "$SMPROGRAMS\Blender Animation Cinematics NSIS\Blender.lnk" "$INSTDIR\blender.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BlenderAnimationCinematicsNSIS" "DisplayName" "Blender Animation and Cinematics (NSIS)"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BlenderAnimationCinematicsNSIS" "UninstallString" '$\"$INSTDIR\uninstall.exe$\"'
SectionEnd
Section /o "Desktop shortcut" Desktop
  CreateShortcut "$DESKTOP\Blender Animation Cinematics NSIS.lnk" "$INSTDIR\blender.exe"
SectionEnd
Section "Uninstall"
  ; Delete only known package files; preserve unrelated files in the directory.
  !include "${ManifestPath}"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Blender Animation Cinematics NSIS.lnk"
  Delete "$SMPROGRAMS\Blender Animation Cinematics NSIS\Blender.lnk"
  RMDir "$SMPROGRAMS\Blender Animation Cinematics NSIS"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BlenderAnimationCinematicsNSIS"
SectionEnd

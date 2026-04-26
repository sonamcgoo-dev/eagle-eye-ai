# AI Eagle Eye - Windows Installer

[Setup]
AppId={{A7E3B9C2-4D5F-6A8B-9C0D-1E2F3A4B5C6D}
AppName=AI Eagle Eye
AppVersion=1.0.0
AppPublisher=AI Eagle Eye
DefaultDirName={autopf}\AI Eagle Eye
DefaultGroupName=AI Eagle Eye
OutputDir=installer_output
OutputBaseFilename=AI_Eagle_Eye_Setup_1.0.0
SetupIconFile=compiler:DefaultSetupIcon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64

[Languages]
Name: english; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "launchonstartup"; Description: "Launch AI Eagle Eye on Windows startup"; GroupDescription: "Startup Options:"

[Files]
; Main application files
Source: "backend\app\*"; DestDir: "{app}\app"; Flags: recursesubdirs ignoreversion
Source: "backend\*"; DestDir: "{app}\backend"; Flags: recursesubdirs ignoreversion
Source: "AI_Eagle_Eye.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\AI Eagle Eye"; Filename: "{app}\AI_Eagle_Eye.bat"
Name: "{autodesktop}\AI Eagle Eye"; Filename: "{app}\AI_Eagle_Eye.bat"; Tasks: desktopicon

[Run]
Filename: "{app}\AI_Eagle_Eye.bat"; Description: "Launch AI Eagle Eye"; Flags: nowait postinstall skipifsilent

[Code]
var
  PythonInstalled: Boolean;

function IsPythonInstalled: Boolean;
var
  ResultCode: Integer;
begin
  Result := Exec('python', '--version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  PythonInstalled := Result;
end;

function InitializeSetup(): Boolean;
begin
  if not IsPythonInstalled then
  begin
    MsgBox('Python is not installed!' + #13 + #13 +
           'Please install Python 3.11+ from python.org' + #13 +
           'Make sure to check "Add Python to PATH" during installation.',
           mbError, MB_OK);
    Result := False;
  end
  else
    Result := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // Create startup shortcut if selected
    if IsTaskSelected('launchonstartup') then
    begin
      CreateShellLink(
        ExpandConstant('{userstartup}\AI Eagle Eye.lnk'),
        'Launch AI Eagle Eye',
        ExpandConstant('{app}\AI_Eagle_Eye.bat'),
        '',
        ExpandConstant('{app}'),
        SW_SHOWNORMAL
      );
    end;
  end;
end;

[InstallDelete]
Type: filesandordirs; Name: "{app}\backend\venv"

[UninstallDelete]
Type: filesandordirs; Name: "{app}\storage"

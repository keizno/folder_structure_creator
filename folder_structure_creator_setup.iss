[Setup]
AppId={{7F4176F6-5920-4AE6-AA80-7543564D0646}}
AppName=folder_structure_creator
AppVersion=0.3
VersionInfoVersion=0.3
DefaultDirName={autopf}\folder_structure_creator
DefaultGroupName=folder_structure_creator
OutputBaseFilename=folder_structure_creator(0.3)
OutputDir=dist
Compression=lzma2
SolidCompression=yes
SetupIconFile=myTools.ico
DisableProgramGroupPage=yes
UninstallFilesDir={app}
ArchitecturesInstallIn64BitMode=x64os
PrivilegesRequired=admin

[VersionInfo]
FileVersion=0.3
ProductVersion=0.3
FileDescription=folder_structure_creator
ProductName=folder_structure_creator
CompanyName=SKB

[Languages]
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
BeveledLabel=이 프로그램은 업무 효율성 향상을 위해 개발된 프로그램을 설치 합니다.

[Tasks]
Name: "desktopicon"; Description: "바탕화면에 아이콘 생성"; GroupDescription: "추가 아이콘"

[Files]
Source: "F:\github@keizno\folder_structure_creator\dist\FolderStructureCreator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\FolderStructureCreator"; Filename: "{app}\FolderStructureCreator.exe"
Name: "{commondesktop}\FolderStructureCreator"; Filename: "{app}\FolderStructureCreator.exe"; Tasks: desktopicon

[Code]
function GetUserProfile(): String;
begin
  Result := GetEnv('USERPROFILE');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  UserProfile: String;
  FilesToDelete: array[0..0] of String;
  I: Integer;
  AnyFileExists: Boolean;
begin
  if CurUninstallStep = usUninstall then
  begin
    UserProfile := GetUserProfile();
    if UserProfile = '' then Exit;

    FilesToDelete[0] := UserProfile + '\FolderStructureCreator/settings.json';

    AnyFileExists := False;
    for I := 0 to GetArrayLength(FilesToDelete) - 1 do
    begin
      if FileExists(FilesToDelete[I]) then
      begin
        AnyFileExists := True;
        Break;
      end;
    end;

    if AnyFileExists then
    begin
      if MsgBox('설정 파일이 존재합니다. 모두 삭제하시겠습니까?', mbConfirmation, MB_YESNO) = IDYES then
      begin
        for I := 0 to GetArrayLength(FilesToDelete) - 1 do
        begin
          if FileExists(FilesToDelete[I]) then
            if not DeleteFile(FilesToDelete[I]) then
              MsgBox('삭제 실패: ' + FilesToDelete[I], mbError, MB_OK);
        end;
      end;
    end;
  end;
end;

function IsAppInstalled(): Boolean;
var
  SubKeyNames: TArrayOfString;
  I: Integer;
  AppId, DisplayName: String;
begin
  Result := False;
  AppId := '7F4176F6-5920-4AE6-AA80-7543564D0646';  
  
  if RegGetSubkeyNames(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall', SubKeyNames) then
  begin
    for I := 0 to GetArrayLength(SubKeyNames) - 1 do
    begin
      if Pos(AppId, UpperCase(SubKeyNames[I])) > 0 then
      begin
        Result := True;
        Exit;
      end;
      if RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'DisplayName', DisplayName) then
      begin
        if Pos('folder_structure_creator', DisplayName) > 0 then
        begin
          Result := True;
          Exit;
        end;
      end;
    end;
  end;
  
  if RegGetSubkeyNames(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall', SubKeyNames) then
  begin
    for I := 0 to GetArrayLength(SubKeyNames) - 1 do
    begin
      if Pos(AppId, UpperCase(SubKeyNames[I])) > 0 then
      begin
        Result := True;
        Exit;
      end;
      if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'DisplayName', DisplayName) then
      begin
        if Pos('folder_structure_creator', DisplayName) > 0 then
        begin
          Result := True;
          Exit;
        end;
      end;
    end;
  end;
end;

function GetUninstallString(): String;
var
  SubKeyNames: TArrayOfString;
  I: Integer;
  AppId, DisplayName, UninstallString: String;
begin
  Result := '';
  AppId := '7F4176F6-5920-4AE6-AA80-7543564D0646';  
  
  if RegGetSubkeyNames(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall', SubKeyNames) then
  begin
    for I := 0 to GetArrayLength(SubKeyNames) - 1 do
    begin
      if Pos(AppId, UpperCase(SubKeyNames[I])) > 0 then
      begin
        if RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'UninstallString', UninstallString) then
        begin
          Result := UninstallString;
          Exit;
        end;
      end;
      if RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'DisplayName', DisplayName) then
      begin
        if Pos('folder_structure_creator', DisplayName) > 0 then
        begin
          if RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'UninstallString', UninstallString) then
          begin
            Result := UninstallString;
            Exit;
          end;
        end;
      end;
    end;
  end;
  
  if RegGetSubkeyNames(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall', SubKeyNames) then
  begin
    for I := 0 to GetArrayLength(SubKeyNames) - 1 do
    begin
      if Pos(AppId, UpperCase(SubKeyNames[I])) > 0 then
      begin
        if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'UninstallString', UninstallString) then
        begin
          Result := UninstallString;
          Exit;
        end;
      end;
      if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'DisplayName', DisplayName) then
      begin
        if Pos('folder_structure_creator', DisplayName) > 0 then
        begin
          if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + SubKeyNames[I], 'UninstallString', UninstallString) then
          begin
            Result := UninstallString;
            Exit;
          end;
        end;
      end;
    end;
  end;
end;

function InitializeSetup(): Boolean;
var
  UninstallExe: String;
  ResultCode: Integer;
begin
  Result := True;

  if IsAppInstalled() then
  begin
    if MsgBox('이미 folder_structure_creator가 설치되어 있습니다. 제거 후 재설치하시겠습니까?', mbConfirmation, MB_YESNO) = IDYES then
    begin
      UninstallExe := GetUninstallString();
      if UninstallExe <> '' then
      begin
        UninstallExe := RemoveQuotes(UninstallExe);
        if Exec(UninstallExe, '/SILENT', '', SW_SHOW, ewWaitUntilTerminated, ResultCode) then
        begin
          Result := True;
        end
        else begin
          MsgBox('이전 버전 제거에 실패했습니다. (코드: ' + IntToStr(ResultCode) + ')', mbError, MB_OK);
          Result := False;
        end;
      end
      else begin
        MsgBox('이전 설치 정보를 찾을 수 없습니다.', mbError, MB_OK);
        Result := False;
      end;
    end
    else begin
      Result := False;
    end;
  end;
end;

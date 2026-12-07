[Setup]
AppId={{A353ACC0-936E-4247-AE41-0BE17A65C938}
AppName=MacroPad
AppVersion=1.2.0
VersionInfoVersion=1.2.0.0
SetupIconFile=MacroPad.ico
MinVersion=10.0.22000
DefaultDirName={localappdata}\Programs\MacroPad
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
DefaultGroupName=MacroPad
DisableProgramGroupPage=yes
OutputDir=release
OutputBaseFilename=MacroPad_Setup
RestartApplications=no
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\MacroPad.exe

[Files]
Source: "release\MacroPad.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "cp210x.ps1"; Flags: dontcopy

[Icons]
Name: "{autoprograms}\MacroPad"; Filename: "{app}\MacroPad.exe"; WorkingDir: "{app}"
Name: "{userstartup}\MacroPad"; Filename: "{app}\MacroPad.exe"; Parameters: "--startup"; WorkingDir: "{app}"

[Run]
Filename: "{app}\MacroPad.exe"; Parameters: "--startup"; Description: "Pokreni MacroPad u pozadini"; Flags: nowait postinstall skipifsilent; Check: CanLaunch

[Code]
const
  DriverPage = 'https://www.silabs.com/software-and-tools/usb-to-uart-bridge-vcp-drivers';
var
  RestartDriver: Boolean;

function InitializeSetup(): Boolean;
var V: TWindowsVersion;
begin
  GetWindowsVersionEx(V);
  Result := (V.Major = 10) and (V.Build >= 22000) and (V.ProductType = 1);
  if not Result then MsgBox('MacroPad zahtijeva Windows 11 x64.', mbError, MB_OK);
end;

function Driver(const Args: String): Integer;
var Code: Integer;
begin
  Result := 20;
  if Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      '-NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File "' +
      ExpandConstant('{tmp}\cp210x.ps1') + '" ' + Args, '', SW_HIDE, ewWaitUntilTerminated, Code)
    then Result := Code;
  Log(Format('CP210x: %d', [Result]));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code, Browser: Integer; Archive: String;
begin
  Result := '';
  ExtractTemporaryFile('cp210x.ps1');
  Code := Driver('-Mode Check');
  if Code = 10 then begin
    if WizardSilent then begin
      Result := 'Za tihu instalaciju prvo postavite službeni CP210x VCP driver ili pokrenite interaktivni installer.';
      exit;
    end;
    Code := Driver('-Mode Install');
    if (Code = 21) and not WizardSilent then begin
      if MsgBox('Automatsko preuzimanje nije uspjelo. Otvoriti službenu Silicon Labs stranicu? Preuzmite CP210x Universal Windows Driver, zatim odaberite ZIP.', mbConfirmation, MB_YESNO) = IDYES then begin
        ShellExec('open', DriverPage, '', '', SW_SHOW, ewNoWait, Browser);
        Archive := '';
        if GetOpenFileName('Odaberite službeni CP210x Universal Windows Driver', Archive, '', 'ZIP (*.zip)|*.zip', 'zip')
          then Code := Driver('-Mode Install -Archive "' + Archive + '"');
      end;
    end;
  end;
  RestartDriver := Code = 14;
  if (Code <> 0) and not RestartDriver then
    Result := Format('CP210x driver nije potvrđen (kod %d). Provjerite pristup službenom paketu, digitalni potpis i dozvolu za instalaciju drivera. Nakon instalacije drivera ponovite pokušaj. %s', [Code, DriverPage]);
end;

function NeedRestart(): Boolean;
begin
  Result := RestartDriver;
end;

function CanLaunch(): Boolean;
begin
  Result := not RestartDriver;
end;

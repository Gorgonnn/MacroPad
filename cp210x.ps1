# Runs as the installing user. Only Windows pnputil receives elevation.
param([ValidateSet('Check', 'Install')][string]$Mode = 'Check', [string]$Archive)
$ErrorActionPreference = 'Stop'
$pnputil = Join-Path $env:SystemRoot 'System32\pnputil.exe'

function Get-DriverState {
    $device = @(Get-CimInstance Win32_PnPEntity -Filter "PNPDeviceID LIKE 'USB%'" |
        Where-Object { $_.PNPDeviceID -match '^USB\\VID_10C4&PID_EA60(?:&|\\)' })
    if ($device.ConfigManagerErrorCode -contains 14) { return 14 }
    if ($device.Count -and @($device | Where-Object {
        $_.ConfigManagerErrorCode -ne 0 -or $_.Service -ne 'silabser'
    }).Count) { return 10 }
    $packages = & $pnputil /enum-drivers /class '{4d36e978-e325-11ce-bfc1-08002be10318}'
    if ($LASTEXITCODE) { throw "pnputil /enum-drivers: $LASTEXITCODE" }
    foreach ($entry in (($packages -join "`n") -split '\n\s*\n')) {
        if ($entry -notmatch '(?im):\s*(?:silabser|slabvcp)\.inf\s*$' -or
            $entry -notmatch '(?im):\s*Silicon Lab' -or $entry -notmatch '(?i)\b(oem\d+\.inf)\b') { continue }
        $published = Join-Path "$env:SystemRoot\INF" $Matches[1]
        $infText = Get-Content -LiteralPath $published -Raw
        if ($infText -match '(?i)USB\\VID_10C4&PID_EA60' -and $infText -match '(?i)NTamd64') { return 0 }
    }
    return 10
}

$work = $null
try {
    $state = Get-DriverState
    if ($Mode -eq 'Check' -or $state -ne 10) { exit $state }
    $work = Join-Path ([IO.Path]::GetTempPath()) ('MacroPad-VCP-' + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $work | Out-Null
    if (!$Archive) {
        $Archive = Join-Path $work 'CP210x.zip'
        try {
            Invoke-WebRequest -UseBasicParsing -Uri 'https://www.silabs.com/documents/public/software/CP210x_Universal_Windows_Driver.zip' -OutFile $Archive
        } catch { exit 21 }
    }
    Expand-Archive -LiteralPath $Archive -DestinationPath (Join-Path $work 'driver')
    $inf = @(Get-ChildItem (Join-Path $work 'driver') -Recurse -Filter silabser.inf -File)
    if ($inf.Count -ne 1) { throw 'Expected one silabser.inf' }
    $text = Get-Content -LiteralPath $inf[0].FullName -Raw
    if ($text -notmatch '(?i)USB\\VID_10C4&PID_EA60' -or $text -notmatch '(?i)Silicon Lab' -or
        $text -notmatch '(?i)NTamd64' -or $text -notmatch '(?im)^\s*CatalogFile(?:\.NTamd64)?\s*=\s*(silabser\.cat)\s*(?:;.*)?$') {
        throw 'Unexpected CP210x INF'
    }
    $catalog = Join-Path $inf[0].DirectoryName $Matches[1]
    $sig = Get-AuthenticodeSignature -LiteralPath $catalog
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Microsoft Windows Hardware Compatibility Publisher') {
        throw 'Invalid WHQL catalog signature'
    }
    $license = Join-Path $inf[0].DirectoryName 'SLAB_License_Agreement_VCP_Windows.txt'
    $terms = Get-Content -LiteralPath $license -Raw
    Add-Type -AssemblyName System.Windows.Forms
    $form = New-Object Windows.Forms.Form
    $form.Text = 'Silicon Labs CP210x - uvjeti licence'
    $form.Width = 750
    $form.Height = 520
    $form.StartPosition = 'CenterScreen'
    $box = New-Object Windows.Forms.TextBox
    $box.Multiline = $true
    $box.ReadOnly = $true
    $box.ScrollBars = 'Vertical'
    $box.Dock = 'Fill'
    $box.Text = $terms
    $accept = New-Object Windows.Forms.Button
    $accept.Text = 'Prihvaćam uvjete i instaliram driver'
    $accept.Dock = 'Bottom'
    $accept.Height = 36
    $accept.DialogResult = 'OK'
    $form.Controls.Add($box)
    $form.Controls.Add($accept)
    if ($form.ShowDialog() -ne 'OK') { exit 22 }
    $process = Start-Process $pnputil -Verb RunAs -ArgumentList @('/add-driver', ('"' + $inf[0].FullName + '"'), '/install') -Wait -PassThru -WindowStyle Hidden
    if ($process.ExitCode -in 3010,1641) { exit 14 }
    if ($process.ExitCode) { throw "pnputil /add-driver: $($process.ExitCode)" }
    exit (Get-DriverState)
} catch {
    [Console]::Error.WriteLine($_)
    exit 20
} finally {
    if ($work) {
        $full = [IO.Path]::GetFullPath($work)
        if ([IO.Path]::GetDirectoryName($full) -eq [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') -and
            [IO.Path]::GetFileName($full) -match '^MacroPad-VCP-[0-9a-f-]{36}$') {
            Remove-Item -LiteralPath $full -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}

param(
    [string]$Python = "$PSScriptRoot\.venv\Scripts\python.exe",
    [string]$ISCC = "ISCC.exe",
    [switch]$AppOnly
)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $build = Join-Path $env:TEMP 'MacroPad-build-1.2.0'
    New-Item -ItemType Directory -Force $build | Out-Null
    & $Python -B -m PyInstaller --noconfirm --onefile --windowed --name MacroPad --icon "$PSScriptRoot\MacroPad.ico" --add-data "${PSScriptRoot}\MacroPad.ico:." --version-file "$PSScriptRoot\windows-version.txt" --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --specpath $build --workpath "$build\work" --distpath "$PSScriptRoot\release" main.py
    if ($LASTEXITCODE) { throw "PyInstaller: $LASTEXITCODE" }
    if (!$AppOnly) {
        & $ISCC /Qp MacroPad.iss
        if ($LASTEXITCODE) { throw "Inno Setup: $LASTEXITCODE" }
    }
} finally { Pop-Location }

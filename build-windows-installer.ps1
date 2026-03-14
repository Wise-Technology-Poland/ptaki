$ErrorActionPreference = "Stop"

$venvDir = Join-Path $PSScriptRoot ".venv"
$pythonExe = Join-Path $venvDir "Scripts\python.exe"
$pyInstallerExe = Join-Path $venvDir "Scripts\pyinstaller.exe"
$isccCandidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles}\Inno Setup 6\ISCC.exe"
)

if (-not (Test-Path $venvDir)) {
    python -m venv $venvDir
}

. (Join-Path $venvDir "Scripts\Activate.ps1")

python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

if (Test-Path "build") {
    Remove-Item "build" -Recurse -Force
}

if (Test-Path "dist\\BirdMonitor") {
    Remove-Item "dist\\BirdMonitor" -Recurse -Force
}

& $pyInstallerExe `
    --noconfirm `
    --clean `
    --windowed `
    --name BirdMonitor `
    --add-data "app\\templates;app\\templates" `
    --add-data "app\\static;app\\static" `
    --collect-all birdnet `
    --collect-all imageio_ffmpeg `
    --collect-all soundfile `
    run_desktop.py

$isccPath = $isccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($isccPath) {
    & $isccPath "installer\\BirdMonitor.iss"
    Write-Host "Gotowy instalator: dist-installer\\BirdMonitor-Setup.exe"
} else {
    Write-Host "PyInstaller zbudowal aplikacje w dist\\BirdMonitor\\."
    Write-Host "Inno Setup nie jest zainstalowane, wiec pelny instalator .exe nie zostal zbudowany."
    Write-Host "Zainstaluj Inno Setup 6 i uruchom ten skrypt ponownie, aby wygenerowac setup.exe."
}

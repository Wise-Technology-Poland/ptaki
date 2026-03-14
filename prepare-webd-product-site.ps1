$ErrorActionPreference = "Stop"

$sourceDir = Join-Path $PSScriptRoot "product-site"
$deployRoot = Join-Path $PSScriptRoot "deploy"
$deployDir = Join-Path $deployRoot "webd-product-site"
$zipPath = Join-Path $deployRoot "webd-product-site.zip"

if (-not (Test-Path $sourceDir)) {
    throw "Nie znaleziono katalogu product-site: $sourceDir"
}

New-Item -ItemType Directory -Force -Path $deployRoot | Out-Null

if (Test-Path $deployDir) {
    Remove-Item $deployDir -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $deployDir | Out-Null
Copy-Item -Path (Join-Path $sourceDir "*") -Destination $deployDir -Recurse -Force
Copy-Item -Path (Join-Path $sourceDir ".htaccess") -Destination $deployDir -Force

if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Compress-Archive -Path (Join-Path $deployDir "*"), (Join-Path $deployDir ".htaccess") -DestinationPath $zipPath

Write-Host "Gotowy katalog deploy: $deployDir"
Write-Host "Gotowe archiwum ZIP:   $zipPath"
Write-Host "Wrzuć zawartosc katalogu lub ZIP do public_html domeny w WEBD.pl."

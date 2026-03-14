$ErrorActionPreference = "Stop"

$siteDir = Join-Path $PSScriptRoot "product-site"

if (-not (Test-Path $siteDir)) {
    throw "Nie znaleziono katalogu strony: $siteDir"
}

$candidatePorts = @(4173, 8081, 8088, 9001, 9010)
$selectedPort = $null

foreach ($port in $candidatePorts) {
    $listener = $null
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $port)
        $listener.Start()
        $listener.Stop()
        $selectedPort = $port
        break
    } catch {
        if ($listener) {
            $listener.Stop()
        }
    }
}

if (-not $selectedPort) {
    throw "Nie znaleziono wolnego portu w puli: $($candidatePorts -join ', ')"
}

$url = "http://127.0.0.1:$selectedPort"

Write-Host "Uruchamiam landing page na $url"
Start-Process $url
python -m http.server $selectedPort --bind 127.0.0.1 --directory $siteDir

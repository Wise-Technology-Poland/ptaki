$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

. .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

$candidatePorts = @(8000, 8011, 8080, 8765, 9000)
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

Write-Host "Uruchamiam aplikację na http://127.0.0.1:$selectedPort"
python -m uvicorn app.main:app --host 127.0.0.1 --port $selectedPort

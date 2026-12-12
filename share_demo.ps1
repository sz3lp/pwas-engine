# PWAS 1-Click Public Demo Tunnel (PowerShell)
# Provides instant, secure public HTTPS access to local PWAS web interface using Cloudflare Tunnel (cloudflared).
[CmdletBinding()]
param(
    [string]$Pin = $env:PWAS_DEMO_PIN,
    [int]$Port = 8000
)

$Host.UI.RawUI.WindowTitle = "PWAS 1-Click Public Demo Tunnel"

Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "    PWAS | 1-Click Public Commercial Demo Launcher (cloudflared)" -ForegroundColor White
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""

$pwasRoot = $PSScriptRoot
Set-Location $pwasRoot
$env:PYTHONPATH = $pwasRoot

if ($Pin) {
    $env:PWAS_DEMO_PIN = $Pin
    $pinDir = "$pwasRoot\data"
    if (-not (Test-Path $pinDir)) { New-Item -ItemType Directory -Path $pinDir -Force | Out-Null }
    Set-Content -Path "$pinDir\demo_pin.txt" -Value $Pin -Encoding UTF8 -Force
    Write-Host "[+] Demo Access Gate ACTIVE with PIN configured: $Pin" -ForegroundColor Yellow
} else {
    Write-Host "[*] Demo Access Gate: Open (Set `$env:PWAS_DEMO_PIN or pass -Pin to enforce PIN protection)" -ForegroundColor Gray
}

# 1. Locate cloudflared.exe (Air-gap safe: zero automatic external binary downloads)
$cloudflaredExe = "$pwasRoot\cloudflared.exe"
if (-not (Test-Path $cloudflaredExe)) {
    $cfInPath = Get-Command cloudflared -ErrorAction SilentlyContinue
    if ($cfInPath) {
        $cloudflaredExe = $cfInPath.Source
    } else {
        Write-Host "[!] Cloudflare Tunnel binary (cloudflared.exe) not found locally." -ForegroundColor Yellow
        Write-Host "[*] Air-gap security policy active: Automatic external downloads from GitHub are disabled." -ForegroundColor Cyan
        Write-Host "[*] Access PWAS locally at: http://127.0.0.1:$Port" -ForegroundColor Green
        Write-Host "[*] For remote demonstrations, connect via enterprise VPN or place an approved cloudflared.exe binary in this folder." -ForegroundColor White
        Read-Host "Press Enter to exit..."
        exit 0
    }
}

Write-Host "[+] Using Cloudflare Tunnel Binary: $cloudflaredExe" -ForegroundColor Green

# 2. Check if local PWAS server is already running on port 8000
$serverRunning = $false
try {
    $tcp = New-Object System.Net.Sockets.TcpClient
    $tcp.Connect("127.0.0.1", $Port)
    $serverRunning = $true
    $tcp.Close()
} catch {
    $serverRunning = $false
}

$pythonExe = "C:\Program Files\Python312\python.exe"
if (-not (Test-Path $pythonExe)) {
    $cmdPython = Get-Command python -ErrorAction SilentlyContinue
    if ($cmdPython) { $pythonExe = $cmdPython.Source }
}

if (-not $serverRunning) {
    Write-Host "[*] Starting local PWAS Air-Gapped Compliance Server on http://127.0.0.1:$Port..." -ForegroundColor Cyan
    Start-Process -FilePath $pythonExe -ArgumentList "-m uvicorn api.server:app --host 127.0.0.1 --port $Port" -WindowStyle Minimized
    Start-Sleep -Seconds 2
} else {
    Write-Host "[+] Local PWAS Compliance Server is already running on port $Port." -ForegroundColor Green
}

Write-Host ""
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "  LAUNCHING PUBLIC HTTPS CLOUDFLARE TUNNEL..." -ForegroundColor Yellow
Write-Host "  Prospects / consultants can access the live drag-and-drop BOM audit" -ForegroundColor White
Write-Host "  interface from anywhere during Zoom/phone calls." -ForegroundColor White
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""

& $cloudflaredExe tunnel --url "http://127.0.0.1:$Port"

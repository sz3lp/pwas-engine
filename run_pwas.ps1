# PWAS Enterprise Chemical Compliance Engine - PowerShell Launcher
[CmdletBinding()]
param()

$Host.UI.RawUI.WindowTitle = "PWAS Enterprise Chemical Compliance Engine"

Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "   PWAS | Multi-State Chemical Compliance Engine & Commercial Launchpad" -ForegroundColor White
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""

$pwasRoot = $PSScriptRoot
Set-Location $pwasRoot
$env:PYTHONPATH = $pwasRoot

$pythonExe = "C:\Program Files\Python312\python.exe"
if (-not (Test-Path $pythonExe)) {
    $cmdPython = Get-Command python -ErrorAction SilentlyContinue
    if ($cmdPython) {
        $pythonExe = $cmdPython.Source
    } else {
        Write-Host "[!] ERROR: Python 3.12 was not found at standard path or in system PATH." -ForegroundColor Red
        Read-Host "Press Enter to exit..."
        exit 1
    }
}
Write-Host "[+] Python Executable: $pythonExe" -ForegroundColor Green

Write-Host ""
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "  Launching Air-Gapped Local Server on http://127.0.0.1:8000" -ForegroundColor White
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""

Start-Job -ScriptBlock {
    Start-Sleep -Seconds 2
    Start-Process "http://127.0.0.1:8000"
} | Out-Null

& $pythonExe -m uvicorn api.server:app --host 127.0.0.1 --port 8000

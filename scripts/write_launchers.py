"""Script to generate proper Windows-compatible CRLF batch files and PowerShell scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BAT_CONTENT = """@echo off
setlocal enabledelayedexpansion
title PWAS Enterprise Chemical Compliance Engine

echo =====================================================================
echo    PWAS ^| Multi-State Chemical Compliance Engine ^& Launchpad
echo =====================================================================
echo [*] Checking local environment and dependencies...

set "PYTHON_EXE=C:\\Program Files\\Python312\\python.exe"
if not exist "%PYTHON_EXE%" (
    set "PYTHON_EXE=python"
)

echo [+] Python executable: %PYTHON_EXE%
cd /d "%~dp0"
set "PYTHONPATH=%~dp0"

echo.
echo =====================================================================
echo  Starting Air-Gapped Chemical Compliance Server on http://127.0.0.1:8000
echo  - Washington State: WAC 173-337 (Safer Products Act)
echo  - Minnesota: Minn. Stat. 116.943 (Amara's Law)
echo  - US EPA: TSCA Section 8(a)(7) PFAS Mandatory Rule
echo  - California: Prop 65 ^& DTSC Priority Products
echo  - European Union: REACH SVHC Candidate List ^& Annex XVII
echo =====================================================================
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:8000"

"%PYTHON_EXE%" -m uvicorn api.server:app --host 127.0.0.1 --port 8000
if errorlevel 1 (
    echo.
    echo [!] Server exited with an error.
    pause
)
"""

# PowerShell launcher with ExecutionPolicy bypass helper
PS1_CONTENT = """# PWAS Enterprise Chemical Compliance Engine - PowerShell Launcher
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

$pythonExe = "C:\\Program Files\\Python312\\python.exe"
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
"""

# Write files with explicit Windows CRLF line endings
for bat_name in ["run_pwas.bat", "run.bat"]:
    target = ROOT / bat_name
    with open(target, "wb") as f:
        f.write(BAT_CONTENT.replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii"))
    print(f"Wrote {bat_name} with CRLF")

for ps_name in ["run_pwas.ps1", "run.ps1"]:
    target = ROOT / ps_name
    with open(target, "wb") as f:
        f.write(PS1_CONTENT.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    print(f"Wrote {ps_name} with CRLF")

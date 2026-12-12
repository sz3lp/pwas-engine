@echo off
setlocal enabledelayedexpansion
title PWAS 1-Click Public Demo Tunnel

echo =====================================================================
echo    PWAS ^| 1-Click Public Commercial Demo Launcher (cloudflared)
echo =====================================================================
echo [*] Targeting local PWAS compliance server at http://127.0.0.1:8000...
echo [*] Launching Cloudflare Tunnel (cloudflared) for secure public HTTPS access...

cd /d "%~dp0"
set "PYTHONPATH=%~dp0"

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0share_demo.ps1" -Port 8000 %*
if errorlevel 1 (
    echo.
    echo [!] Tunnel exited with code %errorlevel%.
    pause
)

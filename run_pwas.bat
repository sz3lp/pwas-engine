@echo off
setlocal enabledelayedexpansion
title PWAS Enterprise Chemical Compliance Engine

echo =====================================================================
echo    PWAS ^| Multi-State Chemical Compliance Engine ^& Launchpad
echo =====================================================================
echo [*] Checking local environment and dependencies...

set "PYTHON_EXE=C:\Program Files\Python312\python.exe"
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

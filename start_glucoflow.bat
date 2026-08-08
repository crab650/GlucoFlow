@echo off
setlocal
cd /d "%~dp0"

title GlucoFlow Local Server

set "APP_PYTHON=%~dp0.venv\Scripts\python.exe"

if not exist "%APP_PYTHON%" (
    echo [GlucoFlow] Creating local Python environment...
    python -m venv "%~dp0.venv"
    if errorlevel 1 goto :error

    echo [GlucoFlow] Installing required packages...
    "%APP_PYTHON%" -m pip install -r "%~dp0requirements.txt"
    if errorlevel 1 goto :error
)

echo.
echo [GlucoFlow] Starting at http://127.0.0.1:5111
echo [GlucoFlow] Close this window or press Ctrl+C to stop.
echo.

start "" powershell.exe -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:5111'"
"%APP_PYTHON%" "%~dp0app.py"
goto :end

:error
echo.
echo [GlucoFlow] Startup failed. Please check that Python is installed.
pause

:end
endlocal

@echo off
TITLE OmniCut 24/7 Windows Task Scheduler Installer
echo ============================================================
echo   OMNICUT AI STUDIO - 24/7 AUTONOMOUS WINDOWS SERVICE
echo ============================================================
echo.
echo Installing background task into Windows Task Scheduler...
echo This ensures the OmniCut daemon starts automatically on login
echo and runs silently in the background with zero terminal clutter.
echo.

set SCRIPT_PATH=%~dp0omnicut_daemon.py
set PYTHON_EXE=python

schtasks /create /tn "OmniCutAutonomousDaemon" /tr "%PYTHON_EXE% \"%SCRIPT_PATH%\"" /sc onlogon /f

if %ERRORLEVEL% equ 0 (
    echo.
    echo [SUCCESS] OmniCut Task Scheduler service installed successfully!
    echo Task Name: OmniCutAutonomousDaemon
    echo Trigger: On User Logon
    echo.
    echo To start the service right now manually without logging out:
    echo   schtasks /run /tn "OmniCutAutonomousDaemon"
    echo.
) else (
    echo.
    echo [ERROR] Failed to register Windows scheduled task.
    echo Please right-click this .bat file and select 'Run as Administrator'.
)

pause

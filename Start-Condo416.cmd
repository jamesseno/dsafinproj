@echo off
setlocal
where py >nul 2>&1
if errorlevel 1 (
    python "%~dp0CondoScreening.py"
) else (
    py -3 "%~dp0CondoScreening.py"
)
if errorlevel 1 (
    echo.
    echo Condo 416 could not start. Check the error above.
    pause
    exit /b 1
)

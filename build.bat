@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
    python "%~dp0sdk.py" build %*
) else (
    py -3 "%~dp0sdk.py" build %*
)
exit /b %errorlevel%

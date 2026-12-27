@echo off
rem Starts AI Idea Court on Windows.
cd /d "%~dp0"

rem "py" is the official launcher. "python" can be a Microsoft Store shortcut, so both are tested.
for %%P in ("py -3" "python" "python3") do (
  %%~P -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && (
    %%~P run.py
    goto end
  )
)

echo.
echo Python 3.11 or newer was not found.
echo 1. Download it from https://www.python.org/downloads/
echo 2. In the installer, tick "Add python.exe to PATH".
echo 3. Close this window and start run.bat again.

:end
echo.
if not defined NO_BROWSER pause

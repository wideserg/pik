@echo off
if /I "%~1"=="hidden" goto run
mshta vbscript:CreateObject("WScript.Shell").Run("""%~f0"" hidden",0)(window.close)
exit /b

:run
cd /d "%~dp0"
set "PY=C:\Program Files\Python313\pythonw.exe"

"%PY%" -m pip install -r requirements.txt -q >nul 2>&1
start "" "%PY%" src\app.py
exit /b 0

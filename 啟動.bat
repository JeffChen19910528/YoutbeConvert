@echo off
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1

if not exist ".venv\Scripts\pythonw.exe" (
    echo 尚未安裝，請先執行 install.bat
    pause
    exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" "%~dp0app.py"

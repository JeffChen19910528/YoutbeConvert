@echo off
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1

if not exist ".venv\Scripts\python.exe" (
    echo 建立虛擬環境...
    py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo 找不到 Python，請先安裝 Python 3.10 以上版本。
    pause
    exit /b 1
)

echo 正在安裝／更新必要套件...
".venv\Scripts\python.exe" -m pip install -U -r requirements.txt
if errorlevel 1 (
    echo 套件安裝失敗，請查看上方錯誤訊息。
    pause
    exit /b 1
)

echo.
echo 安裝完成！直接執行「啟動.bat」即可使用。
echo.
pause

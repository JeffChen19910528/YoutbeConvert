@echo off
chcp 65001 >nul
:: 一定要先切到腳本所在目錄，下面的 rmdir 才不會刪到別處的 dist／build
cd /d "%~dp0" || exit /b 1
echo ====================================
echo  YouTube 下載器 — Windows 打包工具
echo ====================================
echo.

echo [1/3] 確認套件...
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv 2>nul || python -m venv .venv
".venv\Scripts\python.exe" -m pip install -q -U -r requirements.txt pyinstaller
if errorlevel 1 (
    echo 套件安裝失敗，請確認已安裝 Python 3.10 以上版本。
    pause
    exit /b 1
)

:: 清除舊的建置產物
echo [2/3] 清除舊版本...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"

:: 執行打包
echo [3/3] 開始打包（可能需要 1-3 分鐘）...
".venv\Scripts\python.exe" -m PyInstaller app.spec

if errorlevel 1 (
    echo.
    echo 打包失敗，請查看上方錯誤訊息。
    pause
    exit /b 1
)

echo.
echo ====================================
echo  打包完成！
echo  執行檔位於：dist\YouTube下載器.exe
echo ====================================
echo.
pause

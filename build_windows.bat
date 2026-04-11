@echo off
chcp 65001 >nul
echo ====================================
echo  YouTube 下載器 — Windows 打包工具
echo ====================================
echo.

:: 確認套件已安裝
echo [1/3] 確認套件...
"C:/Program Files/Python313/python.exe" -m pip install yt-dlp imageio-ffmpeg pyinstaller -q
if errorlevel 1 (
    echo 套件安裝失敗，請確認 Python 路徑正確。
    pause
    exit /b 1
)

:: 清除舊的建置產物
echo [2/3] 清除舊版本...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"

:: 執行打包
echo [3/3] 開始打包（可能需要 1-3 分鐘）...
"C:/Program Files/Python313/python.exe" -m PyInstaller app.spec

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

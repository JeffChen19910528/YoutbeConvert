@echo off
chcp 65001 >nul
echo 正在安裝必要套件...
"C:/Program Files/Python313/python.exe" -m pip install -r requirements.txt
echo.
echo 安裝完成！直接執行「啟動.bat」即可使用。
echo.
pause

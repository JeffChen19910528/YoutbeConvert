"""YouTube 影片下載器 — 執行進入點。

實際邏輯位於 ytdownloader 套件中，此檔案僅作為
啟動.bat 與 PyInstaller 打包的進入點，維持路徑不變。
"""

from ytdownloader.main import main

if __name__ == "__main__":
    main()

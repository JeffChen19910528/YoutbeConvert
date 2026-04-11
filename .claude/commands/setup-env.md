執行 YouTube 下載器的環境建置流程：

1. 確認 Python 版本（需 3.10+）：
   執行 `"C:/Program Files/Python313/python.exe" --version`
   若失敗，嘗試 `python --version`，找到正確的 Python 路徑後後續步驟使用該路徑。

2. 安裝必要套件：
   執行 `"C:/Program Files/Python313/python.exe" -m pip install yt-dlp imageio-ffmpeg`

3. 驗證套件安裝是否成功：
   執行以下 Python 指令確認：
   ```
   "C:/Program Files/Python313/python.exe" -c "import yt_dlp, imageio_ffmpeg, tkinter; print('OK')"
   ```
   應輸出 `OK`。

4. 確認 ffmpeg 內建路徑可用：
   執行 `"C:/Program Files/Python313/python.exe" -c "import imageio_ffmpeg; import os; p=imageio_ffmpeg.get_ffmpeg_exe(); print('ffmpeg exists:', os.path.exists(p))"`
   應輸出 `ffmpeg exists: True`。

5. 測試主程式可正常匯入（不開啟視窗）：
   執行 `"C:/Program Files/Python313/python.exe" -c "import ast, sys; ast.parse(open('app.py').read()); print('app.py syntax OK')"`

6. 回報每個步驟的結果，若有任何步驟失敗，診斷原因並修復後再繼續。

完成後告知使用者可雙擊 `啟動.bat` 開始使用。

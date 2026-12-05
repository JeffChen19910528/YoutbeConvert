執行 YouTube 下載器的打包流程，將 Python 專案打包為獨立執行檔：

1. 確認目前作業系統（Windows / macOS / Linux）

2. 確認專案的 `.venv` 已安裝 `requirements.txt` 與 pyinstaller（打包腳本會自動處理）。

3. 確認 `app.spec` 中的 ffmpeg 路徑是否正確：
   執行 `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`
   若路徑與 spec 檔不符，更新 spec 檔中的 `ffmpeg_dir`。

4. 清除舊的建置產物（dist/、build/ 目錄）

5. 執行打包：
   - Windows：執行 `build_windows.bat` （手動打包用 `.venv/Scripts/python.exe -m PyInstaller app.spec`）
   - macOS/Linux：執行 `bash build_unix.sh`

6. 確認 `dist/` 目錄中產生執行檔，並回報檔案大小。

7. 若打包失敗：
   - 顯示完整錯誤訊息
   - 常見問題：缺少隱藏 import（在 spec 的 hiddenimports 補上）、ffmpeg 路徑錯誤、tkinter 未安裝

完成後告知使用者執行檔位置與檔案大小。

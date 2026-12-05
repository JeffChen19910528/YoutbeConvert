# YouTube 影片下載器

本地端桌面應用程式，可將 YouTube 影片下載並轉換為 MP4、MP3、MKV 格式。
無需手動安裝 ffmpeg，所有依賴皆透過 Python 套件自動管理。

---

## 系統需求

| 項目 | 需求 |
|------|------|
| 作業系統 | Windows 10 / 11 |
| Python | 3.10 以上（建議 3.13） |
| 網路 | 需要連線以下載影片 |

---

## 快速開始

### 第一次使用

1. 確認已安裝 Python（可至 [python.org](https://python.org) 下載）
2. 雙擊執行 `install.bat`（會在專案內建立 `.venv` 並安裝套件）
3. 雙擊 `啟動.bat` 開啟程式

### 日常使用

直接雙擊 `啟動.bat` 即可。

---

## 功能說明

### 格式選項

| 格式 | 說明 | 需要 ffmpeg |
|------|------|------------|
| MP4（影片） | 下載完整影片 | 是（已內建） |
| MP3（純音訊） | 只下載音訊，轉為 192kbps MP3 | 是（已內建） |
| MKV（最高畫質） | 最高品質影片，封裝為 MKV | 是（已內建） |

> ffmpeg 已透過 `imageio-ffmpeg` 套件內建，無需另外安裝。

### 畫質選項（MP4 模式）

| 畫質 | 說明 |
|------|------|
| 最高畫質 | 自動選擇最佳可用畫質 |
| 1080p | Full HD |
| 720p | HD |
| 480p | SD |
| 360p | 低畫質 |

> MP3 模式不需選擇畫質。

---

## 操作步驟

1. 複製 YouTube 影片網址
2. 點擊「貼上」按鈕，或手動貼入網址欄
3. 選擇格式與畫質
4. 點擊「選擇資料夾」設定儲存位置（預設為 `~/Downloads`）
5. 點擊「開始下載」
6. 等待進度條完成，彈出視窗即代表下載成功（下載中可按「取消下載」）

### 限制

- 只接受 `http`／`https` 網址，不接受本機或內部網路位址
- 影片網址若附帶播放清單參數，只下載該影片
- 播放清單網址單次最多下載 50 個項目

---

## 打包為獨立執行檔

不需要對方安裝 Python，直接分享單一執行檔即可使用。

### Windows（打包為 .exe）

```bat
build_windows.bat
```

完成後執行檔在 `dist/YouTube下載器.exe`，可單獨複製分享。

### macOS / Linux（打包為二進位執行檔）

```bash
bash build_unix.sh
```

完成後執行檔在 `dist/YouTube下載器`。

### 注意事項

- 打包約需 1–3 分鐘，產出的 exe 約 40–60 MB（已內含 ffmpeg 與所有套件）
- 在哪個 OS 打包，就只能在該 OS 執行（跨平台需分別打包）
- Windows Defender 可能會誤報，屬正常現象（PyInstaller 打包的 exe 常見問題）

---

## 檔案結構

```
youtbeConvert/
├── app.py                    # 進入點（供 啟動.bat / PyInstaller 使用）
├── ytdownloader/              # 主程式套件
│   ├── main.py                # 啟動流程：檢查依賴 → 建立下載器 → 啟動 UI
│   ├── ui.py                  # Tkinter 圖形介面
│   ├── downloader.py          # 下載邏輯核心（不依賴 UI，可獨立測試）
│   ├── job.py                 # 背景下載工作：執行緒、進度、取消
│   ├── validation.py          # 網址檢查
│   ├── ffmpeg_utils.py        # 套件版本檢查、ffmpeg 路徑解析
│   ├── constants.py           # 格式／畫質等共用常數
│   └── theme.py                # UI 顏色主題
├── tests/                     # 單元測試（pytest）
│   ├── test_downloader.py
│   ├── test_job.py
│   ├── test_validation.py
│   └── test_dependencies.py
├── app.spec                  # PyInstaller 打包設定
├── requirements.txt           # Python 套件清單
├── install.bat                # 一鍵安裝腳本
├── build_windows.bat          # Windows 打包腳本
├── build_unix.sh              # macOS / Linux 打包腳本
├── 啟動.bat                   # 啟動程式（需 Python）
└── README.md                  # 本說明文件
```

各模組職責單一、彼此低耦合：`downloader.py` 不匯入任何 UI 相關套件，因此可在無圖形介面環境下被測試與重複使用；`ui.py` 透過建構子注入 `VideoDownloader`，不直接處理 yt-dlp 細節。下載執行緒不呼叫任何 Tk 方法，只更新 `DownloadJob` 的最新進度，由 UI 每 100ms 讀取一次。

### 執行測試

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## 套件說明

| 套件 | 用途 |
|------|------|
| `yt-dlp` | 下載 YouTube 及其他平台影片 |
| `imageio-ffmpeg` | 內建 ffmpeg 執行檔，用於影音合併與轉換 |
| `pyinstaller` | 將 Python 專案打包為獨立執行檔（僅開發時需要） |

---

## 常見問題

**Q：下載失敗，顯示錯誤訊息？**
- 確認網址正確且影片未設為私人或地區限制
- 重新執行 `install.bat` 更新 yt-dlp

**Q：MP4 下載後沒有聲音？**
- 這是正常現象，ffmpeg 正在合併影像與音訊串流，請等待後處理完成

**Q：要如何更新程式？**
- 重新執行 `install.bat`；若使用打包的 exe，更新後需重新打包

---

## 支援平台

yt-dlp 支援 YouTube 以外的眾多平台，包括：
- YouTube / YouTube Music
- Twitter / X
- Instagram
- Facebook
- 以及數千個其他網站

完整清單請參考 [yt-dlp 支援列表](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)。

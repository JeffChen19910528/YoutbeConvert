"""下拉選單選項與其他共用常數。"""

APP_TITLE = "YouTube 影片下載器"

# 單一網址最多下載的項目數，避免播放清單或惡意頁面塞爆磁碟
MAX_PLAYLIST_ITEMS = 50
# HLS／DASH 分段串流的同時下載片段數
CONCURRENT_FRAGMENTS = 8
SOCKET_TIMEOUT_SECONDS = 30
# 檔名主體上限（位元組），避免超過檔案系統限制
MAX_TITLE_BYTES = 150
# UI 讀取下載進度的間隔
UI_POLL_MS = 100
# 關閉視窗時等待下載停止的上限
CLOSE_TIMEOUT_SECONDS = 10

FORMAT_MP4 = "MP4（影片）"
FORMAT_MP3 = "MP3（純音訊）"
FORMAT_MKV = "MKV（最高畫質）"
FORMAT_OPTIONS = [FORMAT_MP4, FORMAT_MP3, FORMAT_MKV]

QUALITY_BEST = "最高畫質"
QUALITY_DISABLED = "—"
QUALITY_OPTIONS = [QUALITY_BEST, "1080p", "720p", "480p", "360p"]

MP4_QUALITY_FORMATS = {
    QUALITY_BEST: "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best",
    "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
    "720p": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]",
    "480p": "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480]",
    "360p": "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360]",
}

"""下載邏輯核心，不依賴任何 UI 框架，方便獨立測試。"""

from typing import Callable, Optional

from .constants import (
    CONCURRENT_FRAGMENTS,
    FORMAT_MKV,
    FORMAT_MP3,
    MAX_PLAYLIST_ITEMS,
    MAX_TITLE_BYTES,
    MP4_QUALITY_FORMATS,
    QUALITY_BEST,
    SOCKET_TIMEOUT_SECONDS,
)
from .validation import normalize_url

ProgressHook = Callable[[dict], None]
URLValidator = Callable[[str], str]


class _SilentLogger:
    """吞掉 yt-dlp 的主控台輸出（打包後沒有主控台）；錯誤仍以例外拋出。"""

    def debug(self, _msg: str) -> None:
        pass

    info = warning = error = debug


def build_ydl_opts(
    fmt: str,
    quality: str,
    output_dir: str,
    ffmpeg_path: str,
    progress_hook: Optional[ProgressHook] = None,
) -> dict:
    """根據使用者選擇的格式／畫質／輸出目錄組出 yt-dlp 的選項字典。"""
    hooks = [progress_hook] if progress_hook else []
    opts = {
        # 目錄與檔名範本分開傳入，目錄名稱中的 % 才不會被當成範本語法
        "paths": {"home": output_dir},
        "outtmpl": f"%(title).{MAX_TITLE_BYTES}B.%(ext)s",
        "ffmpeg_location": ffmpeg_path,
        "progress_hooks": hooks,
        "postprocessor_hooks": hooks,
        "noplaylist": True,
        "playlistend": MAX_PLAYLIST_ITEMS,
        "concurrent_fragment_downloads": CONCURRENT_FRAGMENTS,
        "socket_timeout": SOCKET_TIMEOUT_SECONDS,
        "quiet": True,
        "noprogress": True,
        "logger": _SilentLogger(),
    }

    if FORMAT_MP3 in fmt:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    elif FORMAT_MKV in fmt:
        opts["format"] = "bestvideo+bestaudio/best"
        opts["merge_output_format"] = "mkv"
    else:
        opts["format"] = MP4_QUALITY_FORMATS.get(quality, MP4_QUALITY_FORMATS[QUALITY_BEST])
        opts["merge_output_format"] = "mp4"

    return opts


class VideoDownloader:
    """包裝 yt-dlp，負責實際執行下載。"""

    def __init__(self, ffmpeg_path: str, url_validator: URLValidator = normalize_url):
        self._ffmpeg_path = ffmpeg_path
        self._validate_url = url_validator

    def download(
        self,
        url: str,
        fmt: str,
        quality: str,
        output_dir: str,
        progress_hook: Optional[ProgressHook] = None,
    ) -> None:
        url = self._validate_url(url)

        import yt_dlp

        opts = build_ydl_opts(fmt, quality, output_dir, self._ffmpeg_path, progress_hook)
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

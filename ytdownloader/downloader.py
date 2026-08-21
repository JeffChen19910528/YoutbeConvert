"""下載邏輯核心，不依賴任何 UI 框架，方便獨立測試。"""

import os
from typing import Callable, Optional

from .constants import FORMAT_MKV, FORMAT_MP3, MP4_QUALITY_FORMATS, QUALITY_BEST

ProgressHook = Callable[[dict], None]


def build_ydl_opts(
    fmt: str,
    quality: str,
    output_dir: str,
    ffmpeg_path: str,
    progress_hook: Optional[ProgressHook] = None,
) -> dict:
    """根據使用者選擇的格式／畫質／輸出目錄組出 yt-dlp 的選項字典。"""
    outtmpl = os.path.join(output_dir, "%(title)s.%(ext)s")
    hooks = [progress_hook] if progress_hook else []

    if FORMAT_MP3 in fmt:
        return {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "ffmpeg_location": ffmpeg_path,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "progress_hooks": hooks,
        }

    if FORMAT_MKV in fmt:
        format_str = "bestvideo+bestaudio/best"
        merge_format = "mkv"
    else:
        format_str = MP4_QUALITY_FORMATS.get(quality, MP4_QUALITY_FORMATS[QUALITY_BEST])
        merge_format = "mp4"

    return {
        "format": format_str,
        "outtmpl": outtmpl,
        "ffmpeg_location": ffmpeg_path,
        "merge_output_format": merge_format,
        "progress_hooks": hooks,
    }


class VideoDownloader:
    """包裝 yt-dlp，負責實際執行下載。"""

    def __init__(self, ffmpeg_path: str):
        self._ffmpeg_path = ffmpeg_path

    def download(
        self,
        url: str,
        fmt: str,
        quality: str,
        output_dir: str,
        progress_hook: Optional[ProgressHook] = None,
    ) -> None:
        import yt_dlp

        opts = build_ydl_opts(fmt, quality, output_dir, self._ffmpeg_path, progress_hook)
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

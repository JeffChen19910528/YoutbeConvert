"""背景下載工作：執行緒、進度與取消。不依賴任何 UI 框架。"""

import gc
import re
import threading
from dataclasses import dataclass
from typing import Optional

from .downloader import VideoDownloader

_ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


@dataclass(frozen=True)
class DownloadRequest:
    """按下下載當下的設定快照，之後 UI 變動不影響進行中的工作。"""

    url: str
    fmt: str
    quality: str
    output_dir: str


@dataclass(frozen=True)
class Progress:
    percent: Optional[float] = None
    speed: Optional[float] = None
    eta: Optional[float] = None
    processing: bool = False


class DownloadJob:
    """
    單一下載工作。

    下載執行緒只覆寫「最新進度」，UI 依固定頻率讀取。每個進度事件成本為
    O(1) 且不呼叫 UI，畫面更新次數只取決於經過時間，與事件數量無關。
    """

    def __init__(self, downloader: VideoDownloader, request: DownloadRequest):
        self.request = request
        self.error: Optional[str] = None
        self._downloader = downloader
        self._latest: Optional[Progress] = None
        self._cancel = threading.Event()
        self._done = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def cancel(self) -> None:
        self._cancel.set()

    def wait(self, timeout: Optional[float] = None) -> bool:
        return self._done.wait(timeout)

    @property
    def done(self) -> bool:
        return self._done.is_set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    @property
    def progress(self) -> Optional[Progress]:
        # 讀寫單一參考在 Python 中是原子操作，Progress 又不可變，不需要鎖
        return self._latest

    def on_progress(self, data: dict) -> None:
        """yt-dlp 的進度回呼，可能由多個下載執行緒呼叫。"""
        if self._cancel.is_set():
            from yt_dlp.utils import DownloadCancelled

            raise DownloadCancelled("使用者取消下載")

        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            percent = None
            if total:
                percent = min(100.0, (data.get("downloaded_bytes") or 0) / total * 100)
            self._latest = Progress(percent, data.get("speed"), data.get("eta"))
        elif status in ("finished", "started", "processing"):
            self._latest = Progress(percent=100.0, processing=True)

    def _run(self) -> None:
        try:
            self._downloader.download(
                url=self.request.url,
                fmt=self.request.fmt,
                quality=self.request.quality,
                output_dir=self.request.output_dir,
                progress_hook=self.on_progress,
            )
        except Exception as e:  # 背景執行緒的所有錯誤都要回報給 UI
            if not self._cancel.is_set():
                self.error = clean_error(str(e) or type(e).__name__)
        finally:
            if self._cancel.is_set():
                # yt-dlp 中斷分段下載時不會關閉 .part 檔，回收後使用者才能刪除或續傳
                gc.collect()
            self._done.set()


def clean_error(message: str) -> str:
    """取第一行、移除終端機色碼，並限制長度。"""
    lines = _ANSI_ESCAPE.sub("", message).strip().splitlines()
    return lines[0].removeprefix("ERROR: ")[:120] if lines else "未知錯誤"


def describe_progress(progress: Progress) -> str:
    if progress.processing:
        return "後處理中（合併 / 轉換）..."
    parts = ["下載中..."]
    if progress.percent is not None:
        parts.append(f"{progress.percent:.1f}%")
    if progress.speed:
        parts.append(f"速度：{progress.speed / 1048576:.2f} MiB/s")
    if progress.eta is not None:
        minutes, seconds = divmod(int(progress.eta), 60)
        parts.append(f"剩餘：{minutes:02d}:{seconds:02d}")
    return "  ".join(parts)

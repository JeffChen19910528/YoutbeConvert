"""相依套件檢查與 ffmpeg 執行檔路徑解析。"""

import importlib.util
import os
import sys
from importlib import metadata

# 低於此版本的 yt-dlp 有已知漏洞（任意檔案寫入／指令注入）
MIN_YTDLP_VERSION = (2026, 7, 4)

_REQUIRED_MODULES = {"yt-dlp": "yt_dlp", "imageio-ffmpeg": "imageio_ffmpeg"}


def find_dependency_problems() -> list[str]:
    """
    回傳相依套件的問題清單，空清單代表通過。

    刻意不在執行期自動 pip install：安裝內容未經使用者同意，也不受版本約束。
    打包後的執行檔已內含套件，直接略過。
    """
    if getattr(sys, "frozen", False):
        return []

    problems = [
        f"缺少套件：{package}"
        for package, module in _REQUIRED_MODULES.items()
        if importlib.util.find_spec(module) is None
    ]
    if not problems:
        try:
            installed = metadata.version("yt-dlp")
            if _parse_version(installed) < MIN_YTDLP_VERSION:
                problems.append(f"yt-dlp {installed} 版本過舊，含已知安全漏洞")
        except (metadata.PackageNotFoundError, ValueError):
            problems.append("無法確認 yt-dlp 版本")
    return problems


def _parse_version(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split(".")[:3])


def get_ffmpeg_path() -> str:
    """
    取得 ffmpeg 執行檔路徑。
    - 一般模式：由 imageio-ffmpeg 套件提供
    - PyInstaller 凍結模式：從打包進去的 _internal 目錄讀取
    """
    import imageio_ffmpeg

    if getattr(sys, "frozen", False):
        base = sys._MEIPASS  # type: ignore[attr-defined]
        binaries_dir = os.path.join(base, "imageio_ffmpeg", "binaries")
        for f in os.listdir(binaries_dir):
            if f.startswith("ffmpeg") and not f.endswith((".md", ".py")):
                return os.path.join(binaries_dir, f)
    return imageio_ffmpeg.get_ffmpeg_exe()

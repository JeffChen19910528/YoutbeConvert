"""相依套件安裝與 ffmpeg 執行檔路徑解析。"""

import os
import sys


def ensure_package(pkg: str, import_name: str | None = None) -> None:
    """確保套件已安裝；執行檔模式下略過（套件已打包進去）。"""
    if getattr(sys, "frozen", False):
        return
    try:
        __import__(import_name or pkg)
    except ImportError:
        import subprocess

        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])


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

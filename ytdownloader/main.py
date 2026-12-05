"""應用程式進入點：檢查相依套件、啟動 UI。"""

import sys

from .ffmpeg_utils import find_dependency_problems, get_ffmpeg_path


def _show_startup_error(message: str) -> None:
    import tkinter as tk
    from tkinter import messagebox

    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("無法啟動", message)
    root.destroy()


def main() -> None:
    problems = find_dependency_problems()
    if problems:
        _show_startup_error("\n".join(problems) + "\n\n請執行 install.bat（或 pip install -U -r requirements.txt）後再試。")
        sys.exit(1)

    from .downloader import VideoDownloader
    from .ui import YoutubeConverterApp

    downloader = VideoDownloader(get_ffmpeg_path())
    app = YoutubeConverterApp(downloader)
    app.mainloop()


if __name__ == "__main__":
    main()

"""應用程式進入點：安裝相依套件、啟動 UI。"""

from .ffmpeg_utils import ensure_package, get_ffmpeg_path


def main() -> None:
    ensure_package("yt-dlp", "yt_dlp")
    ensure_package("imageio-ffmpeg", "imageio_ffmpeg")

    from .downloader import VideoDownloader
    from .ui import YoutubeConverterApp

    ffmpeg_path = get_ffmpeg_path()
    downloader = VideoDownloader(ffmpeg_path)
    app = YoutubeConverterApp(downloader)
    app.mainloop()


if __name__ == "__main__":
    main()

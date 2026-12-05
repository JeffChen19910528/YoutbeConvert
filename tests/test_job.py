import threading

from yt_dlp.utils import DownloadCancelled

from ytdownloader.job import DownloadJob, DownloadRequest, Progress, clean_error, describe_progress

REQUEST = DownloadRequest("https://example.com/v", "mp4", "best", "out")


class FakeDownloader:
    def __init__(self, behaviour):
        self._behaviour = behaviour

    def download(self, **kwargs):
        self._behaviour(kwargs["progress_hook"])


def run(behaviour):
    job = DownloadJob(FakeDownloader(behaviour), REQUEST)
    job.start()
    assert job.wait(5)
    return job


def test_only_latest_progress_is_kept():
    def behaviour(hook):
        for done in range(1, 1001):
            hook({"status": "downloading", "total_bytes": 1000, "downloaded_bytes": done})

    job = run(behaviour)

    assert job.progress == Progress(percent=100.0)
    assert job.error is None


def test_error_is_reported_without_ansi_codes():
    def behaviour(_hook):
        raise RuntimeError("\x1b[0;31mERROR:\x1b[0m boom\nsecond line")

    assert run(behaviour).error == "boom"


def test_cancel_stops_download_and_is_not_an_error():
    started = threading.Event()
    raised = []

    def behaviour(hook):
        started.set()
        try:
            while True:
                hook({"status": "downloading"})
        except DownloadCancelled as e:
            raised.append(e)
            raise

    job = DownloadJob(FakeDownloader(behaviour), REQUEST)
    job.start()
    assert started.wait(5)
    job.cancel()

    assert job.wait(5)
    assert raised and job.cancelled and job.error is None


def test_clean_error_handles_empty_message():
    assert clean_error("") == "未知錯誤"


def test_describe_progress():
    text = describe_progress(Progress(percent=12.34, speed=1048576, eta=75))

    assert "12.3%" in text and "1.00 MiB/s" in text and "01:15" in text

import pytest

from ytdownloader.constants import (
    FORMAT_MKV,
    FORMAT_MP3,
    FORMAT_MP4,
    MAX_PLAYLIST_ITEMS,
    QUALITY_BEST,
)
from ytdownloader.downloader import build_ydl_opts


FFMPEG = "C:/fake/ffmpeg.exe"
OUTPUT_DIR = "C:/downloads"


def test_mp3_options_use_audio_extraction():
    opts = build_ydl_opts(FORMAT_MP3, QUALITY_BEST, OUTPUT_DIR, FFMPEG)

    assert opts["format"] == "bestaudio/best"
    assert opts["postprocessors"][0]["key"] == "FFmpegExtractAudio"
    assert opts["postprocessors"][0]["preferredcodec"] == "mp3"
    assert "merge_output_format" not in opts
    assert opts["ffmpeg_location"] == FFMPEG
    assert opts["paths"] == {"home": OUTPUT_DIR}


def test_mkv_options_merge_to_mkv():
    opts = build_ydl_opts(FORMAT_MKV, QUALITY_BEST, OUTPUT_DIR, FFMPEG)

    assert opts["format"] == "bestvideo+bestaudio/best"
    assert opts["merge_output_format"] == "mkv"


@pytest.mark.parametrize("quality", ["最高畫質", "1080p", "720p", "480p", "360p"])
def test_mp4_options_respect_quality(quality):
    opts = build_ydl_opts(FORMAT_MP4, quality, OUTPUT_DIR, FFMPEG)

    assert opts["merge_output_format"] == "mp4"
    assert f"height<={quality[:-1]}" in opts["format"] or quality == QUALITY_BEST


def test_mp4_unknown_quality_falls_back_to_best():
    opts = build_ydl_opts(FORMAT_MP4, "不存在的畫質", OUTPUT_DIR, FFMPEG)

    best_opts = build_ydl_opts(FORMAT_MP4, QUALITY_BEST, OUTPUT_DIR, FFMPEG)
    assert opts["format"] == best_opts["format"]


def test_progress_hook_is_registered_when_provided():
    def hook(_d):
        pass

    opts = build_ydl_opts(FORMAT_MP4, QUALITY_BEST, OUTPUT_DIR, FFMPEG, progress_hook=hook)
    assert opts["progress_hooks"] == [hook]


def test_progress_hooks_empty_when_not_provided():
    opts = build_ydl_opts(FORMAT_MP4, QUALITY_BEST, OUTPUT_DIR, FFMPEG)
    assert opts["progress_hooks"] == []


@pytest.mark.parametrize("fmt", [FORMAT_MP4, FORMAT_MP3, FORMAT_MKV])
def test_safety_limits_apply_to_every_format(fmt):
    opts = build_ydl_opts(fmt, QUALITY_BEST, "C:/100%(id)s", FFMPEG)

    assert opts["noplaylist"] is True
    assert opts["playlistend"] == MAX_PLAYLIST_ITEMS
    assert opts["paths"] == {"home": "C:/100%(id)s"}
    assert opts["outtmpl"] == "%(title).150B.%(ext)s"

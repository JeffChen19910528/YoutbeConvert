from ytdownloader import ffmpeg_utils


def test_outdated_ytdlp_is_reported(monkeypatch):
    monkeypatch.setattr(ffmpeg_utils.metadata, "version", lambda _name: "2024.03.10")

    assert any("版本過舊" in p for p in ffmpeg_utils.find_dependency_problems())


def test_missing_package_is_reported(monkeypatch):
    monkeypatch.setattr(ffmpeg_utils.importlib.util, "find_spec", lambda _name: None)

    assert len(ffmpeg_utils.find_dependency_problems()) == 2

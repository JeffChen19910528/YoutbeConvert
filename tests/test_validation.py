import pytest

from ytdownloader.validation import InvalidURLError, normalize_url


@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=abc123",
    "http://youtu.be/abc123",
    "  https://music.youtube.com/watch?v=abc123  ",
])
def test_public_urls_are_accepted(url):
    assert normalize_url(url) == url.strip()


def test_scheme_is_added_to_bare_domain():
    assert normalize_url("youtu.be/abc123") == "https://youtu.be/abc123"


@pytest.mark.parametrize("url", [
    "",
    "file:///C:/Windows/win.ini",
    "data:text/plain,hello",
    "ftp://example.com/a.mp4",
    "ytsearch5:test",
    "--exec=calc",
    "https://",
    "https://example.com:99999/",
    "https://example.com/a b",
    "http://localhost/a",
    "http://LOCALHOST./a",
    "http://127.0.0.1:8000/a",
    "http://2130706433/a",
    "http://0x7f.0.0.1/a",
    "http://10.0.0.1/",
    "http://192.168.1.1/",
    "http://169.254.169.254/latest/meta-data/",
    "http://[::1]/",
    "http://[::ffff:127.0.0.1]/",
    "http://user@127.0.0.1/",
])
def test_unsafe_urls_are_rejected(url):
    with pytest.raises(InvalidURLError):
        normalize_url(url)

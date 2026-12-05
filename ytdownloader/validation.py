"""使用者輸入網址的檢查與正規化。"""

import ipaddress
import re
import socket
from urllib.parse import urlsplit

# 省略協定的網址，例如 youtu.be/xxxx 或 www.youtube.com/watch?v=xxxx
_BARE_DOMAIN = re.compile(r"^[\w-]+(\.[\w-]+)+(:\d+)?([/?#]|$)")


class InvalidURLError(ValueError):
    """網址不被允許。"""


def _is_local_host(host: str) -> bool:
    host = host.rstrip(".").lower()
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        try:
            # 處理 2130706433、0x7f.1 這類非標準 IPv4 寫法
            address = ipaddress.ip_address(socket.inet_aton(host))
        except (OSError, ValueError):
            return False
    return not address.is_global


def normalize_url(url: str) -> str:
    """
    僅允許指向公開主機的 http／https 網址，回傳正規化後的網址。

    只檢查使用者輸入的網址本身；伺服器端轉址與 DNS 解析結果不在檢查範圍。
    """
    url = url.strip()
    if not url or any(c.isspace() or not c.isprintable() for c in url):
        raise InvalidURLError("網址格式不正確")
    if "://" not in url:
        if not _BARE_DOMAIN.match(url):
            raise InvalidURLError("請輸入 http 或 https 開頭的網址")
        url = "https://" + url

    try:
        parts = urlsplit(url)
        host = parts.hostname
        parts.port  # 連接埠不合法時會丟出 ValueError
    except ValueError:
        raise InvalidURLError("網址格式不正確") from None

    if parts.scheme.lower() not in ("http", "https"):
        raise InvalidURLError("只支援 http 或 https 網址")
    if not host:
        raise InvalidURLError("網址缺少主機名稱")
    if _is_local_host(host):
        raise InvalidURLError("不允許存取本機或內部網路位址")
    return url

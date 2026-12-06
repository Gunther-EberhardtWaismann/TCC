import os
from urllib.parse import urlsplit

SAFE_METHODS = ("GET", "HEAD", "OPTIONS")
HOST_HEADERS = ("Host", "X-Forwarded-Host", "X-Original-Host")


def cross_site(method, headers):
    if method in SAFE_METHODS or os.environ.get("RELOWISA_ORIGIN_CHECK", "1") == "0":
        return False
    origin = (headers.get("Origin") or "").strip()
    if not origin or origin == "null":
        return False
    host = (urlsplit(origin).netloc or "").lower()
    own = {(headers.get(name) or "").split(",")[0].strip().lower() for name in HOST_HEADERS}
    own.add((os.environ.get("WEBSITE_HOSTNAME") or "").lower())
    own.discard("")
    return bool(own) and host not in own

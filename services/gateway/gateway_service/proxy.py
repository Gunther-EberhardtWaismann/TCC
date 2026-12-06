import tempfile

from relowisa_shared.http.transports import HOP_BY_HOP
from relowisa_shared.security import signing

SPOOL_BYTES = 8 * 1024 * 1024
DROPPED_PREFIXES = ("x-relowisa-", "x-ms-client-principal", "x-ms-token-")
CALLER = "gateway"


def header_name(key):
    return "-".join(part.capitalize() for part in key[5:].split("_"))


def forwarded_headers(environ):
    headers = {}
    for key, value in environ.items():
        if not key.startswith("HTTP_"):
            continue
        name = header_name(key)
        low = name.lower()
        if low in HOP_BY_HOP or low.startswith(DROPPED_PREFIXES):
            continue
        headers[name] = value
    if environ.get("CONTENT_TYPE"):
        headers["Content-Type"] = environ["CONTENT_TYPE"]
    host = environ.get("HTTP_HOST", "")
    if host:
        headers["X-Forwarded-Host"] = environ.get("HTTP_X_FORWARDED_HOST", host)
    headers["X-Forwarded-Proto"] = environ.get("HTTP_X_FORWARDED_PROTO", environ.get("wsgi.url_scheme", "http"))
    client = environ.get("REMOTE_ADDR", "")
    chain = environ.get("HTTP_X_FORWARDED_FOR", "")
    if client or chain:
        headers["X-Forwarded-For"] = ", ".join(part for part in (chain, client) if part)
    return headers


def request_body(environ):
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0:
        return b""
    source = environ["wsgi.input"]
    if length <= SPOOL_BYTES:
        return source.read(length)
    spool = tempfile.SpooledTemporaryFile(max_size=SPOOL_BYTES)
    left = length
    while left > 0:
        chunk = source.read(min(left, 1024 * 1024))
        if not chunk:
            break
        spool.write(chunk)
        left -= len(chunk)
    spool.seek(0)
    return spool


def path_with_query(environ):
    path = environ.get("PATH_INFO", "") or "/"
    query = environ.get("QUERY_STRING", "")
    return path + ("?" + query if query else "")


class Forwarder:

    def __init__(self, registry, timeout=600):
        self.registry = registry
        self.timeout = timeout

    def forward(self, environ, service, session):
        method = environ.get("REQUEST_METHOD", "GET")
        path_qs = path_with_query(environ)
        headers = forwarded_headers(environ)
        body = request_body(environ)
        if hasattr(body, "seek"):
            body.seek(0, 2)
            headers["Content-Length"] = str(body.tell())
            body.seek(0)
        payload = signing.encode_payload(session.to_dict())
        headers.update(signing.sign_headers(method, path_qs, payload, CALLER))
        return self.registry.transport(service).send(method, path_qs, headers, body, self.timeout)


def response_headers(reply):
    return [(k, v) for k, v in reply.headers if k.lower() not in HOP_BY_HOP]

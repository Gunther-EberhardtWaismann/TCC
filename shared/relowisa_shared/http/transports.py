import io
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from urllib.parse import quote, urlsplit

from .isolation import BottleBinding

CHUNK = 64 * 1024
HOP_BY_HOP = frozenset({"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers",
                        "transfer-encoding", "upgrade", "content-length"})


@dataclass
class Reply:
    status: int
    reason: str
    headers: list = field(default_factory=list)
    chunks: object = ()

    def header(self, name, default=None):
        low = name.lower()
        for key, value in self.headers:
            if key.lower() == low:
                return value
        return default

    def read(self):
        data = b"".join(self.chunks)
        self.chunks = (data,)
        return data


def quoted_path(path_qs):
    path, _, query = path_qs.partition("?")
    safe = quote(path.encode("latin-1"), safe="/:@!$&'()*+,;=-._~")
    return safe + ("?" + query if query else "")


class NoRedirect(urllib.request.HTTPRedirectHandler):

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HttpTransport:

    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def send(self, method, path_qs, headers, body=b"", timeout=30):
        url = self.base_url + quoted_path(path_qs)
        if urlsplit(url).scheme not in ("http", "https"):
            raise ValueError("internal services are reached over http or https")
        data = body if (body or method not in ("GET", "HEAD", "DELETE")) else None
        if isinstance(data, (bytes, bytearray)):
            headers = {**headers, "Content-Length": str(len(data))}
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            response = self.opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            response = exc
        status = response.status if hasattr(response, "status") else response.code
        reason = getattr(response, "reason", "") or ""
        pairs = [(k, v) for k, v in response.headers.items()]
        return Reply(status, reason, pairs, read_chunks(response))


def read_chunks(response):
    try:
        while True:
            chunk = response.read(CHUNK)
            if not chunk:
                return
            yield chunk
    finally:
        response.close()


class WsgiTransport:

    def __init__(self, app, host="internal"):
        self.app = app
        self.host = host

    def send(self, method, path_qs, headers, body=b"", timeout=30):
        path, _, query = path_qs.partition("?")
        if hasattr(body, "read"):
            body = body.read()
        body = body or b""
        environ = {
            "REQUEST_METHOD": method, "SCRIPT_NAME": "", "PATH_INFO": path, "QUERY_STRING": query,
            "SERVER_NAME": self.host, "SERVER_PORT": "80", "SERVER_PROTOCOL": "HTTP/1.1",
            "wsgi.version": (1, 0), "wsgi.url_scheme": "http", "wsgi.input": io.BytesIO(body),
            "wsgi.errors": sys.stderr, "wsgi.multithread": True, "wsgi.multiprocess": False,
            "wsgi.run_once": False, "CONTENT_LENGTH": str(len(body)), "HTTP_HOST": self.host,
        }
        for key, value in headers.items():
            name = key.upper().replace("-", "_")
            if name == "CONTENT_TYPE":
                environ["CONTENT_TYPE"] = value
            elif name != "CONTENT_LENGTH":
                environ["HTTP_" + name] = value
        captured = {}

        def start_response(status, response_headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = list(response_headers)
            return lambda data: None

        with BottleBinding():
            result = self.app(environ, start_response)
            try:
                data = b"".join(result)
            finally:
                if hasattr(result, "close"):
                    result.close()
        code, _, reason = captured["status"].partition(" ")
        return Reply(int(code), reason, captured["headers"], (data,))

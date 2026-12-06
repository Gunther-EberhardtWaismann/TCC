import mimetypes
import os
import time
from email.utils import formatdate, parsedate_to_datetime

from relowisa_shared.web.assets import STATIC_DIR

CHUNK = 64 * 1024


def file_chunks(path):
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(CHUNK)
            if not chunk:
                return
            yield chunk


class StaticFiles:

    def __init__(self, folder=STATIC_DIR):
        self.folder = os.path.abspath(folder)

    def locate(self, name):
        full = os.path.abspath(os.path.join(self.folder, name.lstrip("/")))
        if not full.startswith(self.folder + os.sep) or not os.path.isfile(full):
            return None
        return full

    def serve(self, name, environ, cache_control="no-cache"):
        full = self.locate(name)
        if full is None:
            return "404 Not Found", [("Content-Type", "text/plain; charset=utf-8")], [b"Not found"]
        stats = os.stat(full)
        modified = formatdate(stats.st_mtime, usegmt=True)
        headers = [("Last-Modified", modified), ("Cache-Control", cache_control),
                   ("Date", formatdate(time.time(), usegmt=True))]
        since = environ.get("HTTP_IF_MODIFIED_SINCE")
        if since:
            try:
                if parsedate_to_datetime(since.split(";")[0]).timestamp() >= int(stats.st_mtime):
                    return "304 Not Modified", headers, []
            except (TypeError, ValueError):
                pass
        kind, encoding = mimetypes.guess_type(full)
        kind = kind or "application/octet-stream"
        if kind.startswith("text/") or kind in ("application/javascript", "text/javascript"):
            kind += "; charset=UTF-8"
        headers += [("Content-Type", kind), ("Content-Length", str(stats.st_size))]
        if encoding:
            headers.append(("Content-Encoding", encoding))
        if environ.get("REQUEST_METHOD") == "HEAD":
            return "200 OK", headers, []
        return "200 OK", headers, file_chunks(full)

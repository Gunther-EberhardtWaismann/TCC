import re
import time

from relowisa_shared.events import COMPUTER

SKIP = re.compile(r"/(static/|favicon\.ico|health$|\.auth/)")


def request_event(method, path, status, ms):
    return {"kind": "request", "epoch": time.time(), "method": method, "path": path[:300], "status": int(status),
            "ms": int(ms), "computer": COMPUTER}


class RequestJournal:

    def __init__(self, reporter):
        self.reporter = reporter

    def record(self, method, path, status, ms):
        if SKIP.search(path):
            return
        self.reporter.emit(request_event(method, path, status, ms))

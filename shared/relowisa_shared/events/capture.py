import logging
import os
import platform as python_platform
import re
import socket
import sys
import threading
import time
from datetime import datetime

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")
MAX_MESSAGE = 8000
COMPUTER = (os.environ.get("COMPUTERNAME") or socket.gethostname() or "").upper()
PYTHON_WARNING = re.compile(r"^\S.*:\d+: \w*Warning: ")


class ThreadState(threading.local):

    def __init__(self):
        super().__init__()
        self.busy = False


def log_event(level, source, message, service, method=None, path=None, status=None, ms=None):
    return {"kind": "log", "epoch": time.time(), "at": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:23], "level": level,
            "source": source, "computer": COMPUTER, "service": service, "method": method, "path": path,
            "status": status, "ms": ms, "message": str(message)[:MAX_MESSAGE]}


class LineTee:

    def __init__(self, capture, stream, level):
        self.capture = capture
        self.stream = stream
        self.level = level
        self.buffer = ""
        self.warning = False

    def write(self, text):
        if self.stream is not None:
            try:
                self.stream.write(text)
            except Exception:
                pass
        state = self.capture.state
        if state.busy:
            return len(text)
        self.buffer += text
        while "\n" in self.buffer:
            line, self.buffer = self.buffer.split("\n", 1)
            if line.strip():
                state.busy = True
                try:
                    self.capture.write(self.level_of(line), "output", line.rstrip())
                finally:
                    state.busy = False
        return len(text)

    def level_of(self, line):
        if self.level != "ERROR":
            return self.level
        if PYTHON_WARNING.match(line):
            self.warning = True
            return "WARNING"
        if self.warning and line[:1].isspace():
            return "WARNING"
        self.warning = False
        return self.level

    def flush(self):
        if self.stream is not None:
            try:
                self.stream.flush()
            except Exception:
                pass

    def __getattr__(self, name):
        return getattr(self.stream, name)


class LogHandler(logging.Handler):

    def __init__(self, capture):
        super().__init__(level=logging.WARNING)
        self.capture = capture
        self.setFormatter(logging.Formatter("%(message)s"))

    def emit(self, record):
        state = self.capture.state
        if state.busy:
            return
        state.busy = True
        try:
            level = record.levelname if record.levelname in LEVELS else "INFO"
            self.capture.write(level, "python", f"{record.name}: {self.format(record)}")
        finally:
            state.busy = False


class OutputCapture:

    def __init__(self, reporter, service):
        self.reporter = reporter
        self.service = service
        self.state = ThreadState()
        self._lock = threading.Lock()
        self._installed = False

    def write(self, level, source, message, **fields):
        self.reporter.emit(log_event(level, source, message, self.service, **fields))

    def install(self, describe_database):
        with self._lock:
            if self._installed:
                return False
            self._installed = True
        sys.stdout = LineTee(self, sys.stdout, "INFO")
        sys.stderr = LineTee(self, sys.stderr, "ERROR")
        logging.getLogger().addHandler(LogHandler(self))
        self.write("INFO", "start", f"RELOWISA {self.service} started on {COMPUTER} · Python "
                                    f"{python_platform.python_version()} · database {describe_database()}")
        return True

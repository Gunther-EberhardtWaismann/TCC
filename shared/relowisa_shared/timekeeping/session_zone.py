import os
import threading
from datetime import datetime
from zoneinfo import ZoneInfo


def offset_text(offset):
    minutes = int(offset.total_seconds() // 60)
    sign = "-" if minutes < 0 else "+"
    return "%s%02d:%02d" % (sign, abs(minutes) // 60, abs(minutes) % 60)


class SessionZone:

    def __init__(self):
        self._lock = threading.Lock()
        self._name = None

    def set(self, name):
        with self._lock:
            self._name = name or None

    def name(self):
        with self._lock:
            return self._name

    def offset(self):
        name = self.name()
        if name:
            try:
                return offset_text(datetime.now(ZoneInfo(name)).utcoffset())
            except Exception:
                pass
        configured = os.environ.get("MYSQL_TIMEZONE", "").strip()
        if configured:
            return configured
        return offset_text(datetime.now().astimezone().utcoffset())


SESSION_ZONE = SessionZone()

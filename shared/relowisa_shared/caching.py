import threading
import time


class TtlCache:

    def __init__(self, ttl, size=256):
        self.ttl = ttl
        self.size = size
        self._lock = threading.Lock()
        self._values = {}

    def get(self, key, compute):
        now = time.monotonic()
        with self._lock:
            hit = self._values.get(key)
            if hit is not None and now - hit[0] < self.ttl:
                return hit[1]
        value = compute()
        with self._lock:
            if len(self._values) >= self.size:
                oldest = min(self._values, key=lambda k: self._values[k][0])
                self._values.pop(oldest, None)
            self._values[key] = (now, value)
        return value

    def clear(self):
        with self._lock:
            self._values.clear()


class Once:

    def __init__(self, compute):
        self._compute = compute
        self._lock = threading.Lock()
        self._done = False
        self._value = None

    def get(self):
        with self._lock:
            if not self._done:
                self._value = self._compute()
                self._done = True
            return self._value

    def reset(self):
        with self._lock:
            self._done = False
            self._value = None

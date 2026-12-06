import threading
import time


class RateLimiter:

    def __init__(self, limit=20, window=60.0, clock=time.time):
        self.limit = limit
        self.window = window
        self.clock = clock
        self._lock = threading.Lock()
        self._calls = {}

    def allow(self, client):
        now = self.clock()
        with self._lock:
            calls = [t for t in self._calls.get(client, ()) if now - t < self.window]
            if len(calls) >= self.limit:
                self._calls[client] = calls
                return False
            calls.append(now)
            self._calls[client] = calls
            return True

import queue
import sys
import threading
import time

FLUSH_SECONDS = 2
BATCH = 2000


class ActivityReporter:

    def __init__(self, deliver, flush_seconds=FLUSH_SECONDS, maxsize=20000):
        self._deliver = deliver
        self._flush_seconds = flush_seconds
        self._queue = queue.Queue(maxsize=maxsize)
        self._lock = threading.Lock()
        self._started = False
        self._enabled = True

    def disable(self):
        with self._lock:
            self._enabled = False

    def start(self):
        with self._lock:
            if self._started:
                return False
            self._started = True
        threading.Thread(target=self._loop, name="relowisa-activity", daemon=True).start()
        return True

    @property
    def started(self):
        with self._lock:
            return self._started

    def emit(self, event):
        with self._lock:
            if not self._enabled:
                return
        try:
            self._queue.put_nowait(event)
        except queue.Full:
            return

    def drain(self):
        events = []
        try:
            while len(events) < BATCH:
                events.append(self._queue.get_nowait())
        except queue.Empty:
            pass
        return events

    def flush_now(self):
        total = 0
        while True:
            events = self.drain()
            if not events:
                return total
            self._deliver(events)
            total += len(events)

    def _loop(self):
        while True:
            time.sleep(self._flush_seconds)
            try:
                self.flush_now()
            except Exception as exc:
                if sys.__stderr__:
                    sys.__stderr__.write("activity: %s\n" % exc)

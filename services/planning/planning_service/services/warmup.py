import os
import sys
import threading
import traceback


def enabled():
    return os.environ.get("RELOWISA_WARMUP", "1") != "0" and "pytest" not in sys.modules


class Warmup:

    def __init__(self, builders):
        self.builders = tuple(builders)
        self.lock = threading.Lock()
        self.running = False
        self.again = False

    def work(self):
        while True:
            for build in self.builders:
                try:
                    build()
                except Exception:
                    traceback.print_exc()
            with self.lock:
                if not self.again:
                    self.running = False
                    return
                self.again = False

    def start(self, force=False):
        if not (force or enabled()):
            return None
        with self.lock:
            if self.running:
                self.again = True
                return None
            self.running = True
        thread = threading.Thread(target=self.work, daemon=True, name="relowisa-warmup")
        thread.start()
        return thread

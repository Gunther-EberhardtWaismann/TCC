import threading


class LocalApp:

    def __init__(self, name, loader):
        self.name = name
        self.loader = loader
        self._lock = threading.Lock()
        self._app = None

    def load(self):
        app = self._app
        if app is not None:
            return app
        with self._lock:
            if self._app is None:
                self._app = self.loader()
            return self._app

    def __call__(self, environ, start_response):
        return self.load()(environ, start_response)

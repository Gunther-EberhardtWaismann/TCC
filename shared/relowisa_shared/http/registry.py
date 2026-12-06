import os
import threading

from .transports import HttpTransport, WsgiTransport

SERVICES = ("gateway", "identity", "planning", "production", "activity", "assistant", "portal")
DEFAULT_PORT = 8000


def configured_url(name):
    value = os.environ.get("RELOWISA_%s_URL" % name.upper(), "").strip()
    return value or "http://%s:%d" % (name, DEFAULT_PORT)


class ServiceRegistry:

    def __init__(self):
        self._lock = threading.Lock()
        self._local = {}
        self._remote = {}

    def register_local(self, name, app):
        with self._lock:
            self._local[name] = WsgiTransport(app, host=name)

    def forget_local(self):
        with self._lock:
            self._local.clear()

    def local_names(self):
        with self._lock:
            return sorted(self._local)

    def transport(self, name):
        with self._lock:
            if name in self._local:
                return self._local[name]
            url = configured_url(name)
            current = self._remote.get(name)
            if current is None or current.base_url != url.rstrip("/"):
                current = HttpTransport(url)
                self._remote[name] = current
            return current


REGISTRY = ServiceRegistry()

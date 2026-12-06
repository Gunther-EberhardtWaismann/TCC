import importlib
import os
from functools import partial
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from relowisa_shared.db import config
from relowisa_shared.http import REGISTRY

from .local_app import LocalApp

BACKENDS = ("identity", "activity", "assistant", "portal", "production", "planning")


class ThreadingServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class QuietHandler(WSGIRequestHandler):

    def log_message(self, *_args):
        return None


def backend(name):
    return importlib.import_module("%s_service.app" % name).create_app()


def build(registry=REGISTRY):
    registry.forget_local()
    apps = [LocalApp(name, partial(backend, name)) for name in BACKENDS]
    for app in apps:
        registry.register_local(app.name, app)
    for app in apps:
        app.load()
    return importlib.import_module("gateway_service.app").create_app(registry)


def main():
    if not config.enabled():
        print(config.MISSING)
        return 2
    host = os.environ.get("RELOWISA_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = make_server(host, port, build(), server_class=ThreadingServer, handler_class=QuietHandler)
    print("RELOWISA: the seven services in one process on http://%s:%d (%s)" % (host, port, config.describe()))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()
    return 0

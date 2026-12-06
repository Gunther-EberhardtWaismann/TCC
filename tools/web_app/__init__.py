import importlib

from ..paths import install

LABEL = "relowisa"


def create_app():
    install()
    registry = importlib.import_module("relowisa_shared.http").REGISTRY
    link = importlib.import_module("relowisa_shared.service.activity_link")
    link.start_capture(LABEL, link.remote_reporter(registry, LABEL))
    return importlib.import_module("tools.dev_server.server").build(registry)

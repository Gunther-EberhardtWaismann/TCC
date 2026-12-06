import time
from types import MappingProxyType

from relowisa_shared.events import ActivityReporter
from relowisa_shared.http import REGISTRY, ServiceClient

from . import routing
from .activity import RequestJournal
from .principal_resolver import PrincipalResolver
from .proxy import Forwarder, response_headers
from .security_headers import https_location, plain_http, secure
from .static_files import StaticFiles

UNAVAILABLE_PAGE = ("<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>RELOWISA</title>"
                    "<body><h1>Service unavailable</h1><p>Try again in a moment.</p></body></html>")


class StatusLine:
    REASONS = MappingProxyType({200: "OK", 204: "No Content", 301: "Moved Permanently", 302: "Found", 303: "See Other",
                                304: "Not Modified", 307: "Temporary Redirect", 400: "Bad Request", 401: "Unauthorized",
                                403: "Forbidden", 404: "Not Found", 500: "Internal Server Error", 502: "Bad Gateway",
                                503: "Service Unavailable"})

    @classmethod
    def of(cls, status, reason=""):
        return "%d %s" % (status, reason or cls.REASONS.get(status, "Status"))


class GatewayApp:

    def __init__(self, registry=REGISTRY, reporter=None, resolver=None, statics=None):
        self.registry = registry
        self.identity = ServiceClient("identity", "gateway", registry)
        self.activity = ServiceClient("activity", "gateway", registry)
        self.resolver = resolver or PrincipalResolver(self.identity)
        self.reporter = reporter or ActivityReporter(self.deliver)
        self.journal = RequestJournal(self.reporter)
        self.forwarder = Forwarder(registry)
        self.statics = statics or StaticFiles()

    def deliver(self, events):
        self.activity.post_json("/internal/events", {"events": events})

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "") or "/"
        if path == "/health":
            start_response("200 OK", secure([("Content-Type", "text/plain; charset=utf-8")], environ))
            return [b"ok"]
        if plain_http(environ):
            start_response("301 Moved Permanently", secure([("Location", https_location(environ)),
                                                            ("Content-Type", "text/plain; charset=utf-8")], environ))
            return [b"Use HTTPS"]
        if path.startswith("/static/"):
            status, headers, body = self.statics.serve(path[len("/static/"):], environ)
            start_response(status, secure(headers, environ))
            return body
        if path == "/favicon.ico":
            status, headers, body = self.statics.serve("img/notify-192.png", environ, "public, max-age=86400")
            start_response(status, secure(headers, environ))
            return body
        if path.startswith("/internal/") or path == "/internal":
            start_response("404 Not Found", secure([("Content-Type", "text/plain; charset=utf-8")], environ))
            return [b"Not found"]
        return self.proxy(environ, start_response, path)

    def proxy(self, environ, start_response, path):
        started = time.perf_counter()
        method = environ.get("REQUEST_METHOD", "GET")
        session = self.resolver.resolve(environ)
        service = routing.service_for(path)
        try:
            reply = self.forwarder.forward(environ, service, session)
        except OSError:
            self.journal.record(method, path, 503, (time.perf_counter() - started) * 1000)
            start_response("503 Service Unavailable",
                           secure([("Content-Type", "text/html; charset=utf-8"), ("Cache-Control", "no-store")],
                                  environ))
            return [UNAVAILABLE_PAGE.encode("utf-8")]
        self.journal.record(method, path, reply.status, (time.perf_counter() - started) * 1000)
        start_response(StatusLine.of(reply.status, reply.reason), secure(response_headers(reply), environ))
        return reply.chunks


def create_app(registry=REGISTRY, start_reporter=True):
    app = GatewayApp(registry)
    if start_reporter:
        app.reporter.start()
    return app

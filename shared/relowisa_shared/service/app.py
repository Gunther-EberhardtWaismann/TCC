import time

from bottle import Bottle, request, response

from ..web.guard import Guard
from ..web.plugins import MarkingPlugin, TranslationPlugin, html_by_default, no_store_for_html
from .database_routes import DatabaseRoutes

SKIP_LOG = ("/static/", "/favicon.ico", "/health", "/internal/", "/admin/terminal/feed", "/assistant/poll",
            "/bom/import/status", "/bom/api/status")


def started():
    request.environ["relowisa.started"] = time.perf_counter()


def health():
    response.content_type = "text/plain; charset=utf-8"
    return "ok"


def build_app(runtime, routes, after_hooks=(), database=None, before_hooks=()):
    app = Bottle()
    app.add_hook("before_request", html_by_default)
    app.add_hook("before_request", Guard(runtime))
    app.add_hook("before_request", started)
    for hook in before_hooks:
        app.add_hook("before_request", hook)
    app.add_hook("after_request", no_store_for_html)
    for hook in after_hooks:
        app.add_hook("after_request", hook)
    app.install(TranslationPlugin())
    app.install(MarkingPlugin(runtime.engine))
    app.route("/health", method=["GET", "HEAD"], callback=health)
    if database is not None:
        DatabaseRoutes(database).register(app)
    for register in routes:
        register(app)
    return app

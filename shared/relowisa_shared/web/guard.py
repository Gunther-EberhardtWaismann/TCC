import json

from bottle import HTTPResponse, request

from ..i18n import COOKIE, choose_language
from ..security import signing
from ..security.access import Body
from ..security.origin import cross_site
from ..security.policy import PLANT_COOKIE
from ..security.principal import Session
from ..security.screens import screen_of
from . import context, forms
from .denial import denied

INTERNAL_PREFIX = "/internal/"
STOP_SIMULATION = "/admin/simulate/stop"


def path_with_query(environ):
    path = environ.get("PATH_INFO", "") or "/"
    query = environ.get("QUERY_STRING", "")
    return path + ("?" + query if query else "")


def verified(environ):
    headers = {name: request.headers.get(name) for name in (signing.PRINCIPAL_HEADER, signing.CALLER_HEADER,
                                                             signing.TIMESTAMP_HEADER, signing.SIGNATURE_HEADER)}
    return signing.verify_headers(environ.get("REQUEST_METHOD", "GET"), path_with_query(environ), headers)


def session_of(payload_text):
    if not payload_text:
        return Session()
    try:
        return Session.from_dict(signing.decode_payload(payload_text))
    except (ValueError, TypeError, KeyError):
        return Session()


class Guard:

    def __init__(self, runtime):
        self.runtime = runtime

    def __call__(self):
        environ = request.environ
        path = request.path
        if path.startswith(INTERNAL_PREFIX):
            self.internal(environ)
            return
        checked = verified(environ)
        session = session_of(checked[1]) if checked else Session()
        ctx = context.RequestContext(
            runtime=self.runtime, session=session, policy=self.runtime.policy(),
            language=choose_language(request.get_cookie(COOKIE), request.headers.get("Accept-Language", "")),
            plant_cookie=request.get_cookie(PLANT_COOKIE) or "", path=path)
        context.install(environ, ctx)
        self.enforce(ctx, request.method, path)

    def internal(self, environ):
        checked = verified(environ)
        if not checked:
            raise HTTPResponse(json.dumps({"ok": False, "error": "internal call not signed"}), status=401,
                               headers={"Content-Type": "application/json"})
        environ["relowisa.caller"] = checked[0]
        environ["relowisa.session"] = session_of(checked[1])

    def enforce(self, ctx, method, path):
        engine, views = self.runtime.engine, self.runtime.views
        if cross_site(method, request.headers):
            denied(views, "This change came from another site and was refused.")
        if engine.is_public(path):
            return
        user = ctx.user
        if not user.authenticated:
            if user.reason == "auth_disabled":
                denied(views, "Authentication is not enabled on this web app. Turn on Authentication (Microsoft) in "
                              "the cloud provider portal.", 503)
            denied(views, "Sign in with your demo directory account to use the platform.", 401)
        if path == STOP_SIMULATION:
            return
        if user.simulated and method not in ("GET", "HEAD"):
            denied(views, "This is a simulation: changes are not possible. Stop the simulation to change something.")
        if engine.decide(ctx.access(), method, path, Body(method, reader=forms.posted_value)):
            if method in ("GET", "HEAD"):
                self.narrow(ctx)
            return
        if not user.any:
            denied(views, "Your account does not belong to any RELOWISA group. Ask for access to the group of your area.")
        screen_level = ctx.policy.screen_level(user, screen_of(path))
        if method in ("GET", "HEAD"):
            if screen_level == "none":
                denied(views, "The administrator has not given you access to this page.")
            denied(views, "This page is only for administrators." if engine.admin_only(method, path)
                   else "You cannot open this page: it belongs to another department or product family.")
        if screen_level == "view":
            denied(views, "You can only read this page: the administrator did not allow you to change it.")
        denied(views, "You do not have permission for this change. Your groups only allow changes in their own "
                      "departments and families.")

    def narrow(self, ctx):
        try:
            narrowed = ctx.policy.narrow_query(ctx.user, request.path, forms.query_items(),
                                               lambda: self.runtime.machine_codes(ctx), ctx.departments)
        except Exception:
            return
        if narrowed is not None:
            request.environ["QUERY_STRING"] = narrowed
            for key in ("bottle.request.query", "bottle.request.params", "bottle.get"):
                request.environ.pop(key, None)

import traceback

from bottle import redirect, request, response

from relowisa_shared.i18n import COOKIE
from relowisa_shared.parameters import for_request
from relowisa_shared.platform import LEGACY_URLS
from relowisa_shared.web import context
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import fail

from ..services import navigation

YEAR_SECONDS = 365 * 24 * 3600


class PortalRoutes:

    def __init__(self, home, views):
        self.home = home
        self.views = views

    def register(self, app):
        app.route("/", "GET", self.home_page)
        app.route("/tabs", "GET", self.tabs)
        app.route("/about", "GET", self.about)
        app.route("/error", "GET", self.error)
        app.route("/language", "GET", self.language)
        for prefix in LEGACY_URLS:
            app.route(prefix, ["GET", "POST"], self.legacy_handler(prefix))
            app.route(prefix + "/<rest:path>", ["GET", "POST"], self.legacy_handler(prefix))

    def home_page(self):
        return self.views.render("home", stats=self.home.stats(context.require().session))

    def tabs(self):
        wanted = navigation.tab_urls(request.query.getall("u"), for_request()["lists.top_tabs"])
        active = len(wanted) - 1 if request.query.get("active") and wanted else 0
        return self.views.render("tabs", urls=wanted or ["/"], active=active)

    def about(self):
        try:
            values = for_request()
            return self.views.render("about", config_assembly=list(values["schedule.assembly_elements"]),
                                     config_export=list(values["schedule.export_elements"]))
        except Exception as exc:
            traceback.print_exc()
            fail(exc)

    def error(self):
        return self.views.render("error", message=query("message") or query("erro") or "Unknown error")

    @staticmethod
    def language():
        code = query("lang")
        if navigation.valid_language(code):
            response.set_cookie(COOKIE, code, path="/", max_age=YEAR_SECONDS, samesite="Lax")
        redirect(navigation.safe_target(query("next")))

    @staticmethod
    def legacy_handler(prefix):
        def handler(rest=""):
            target = navigation.legacy_target(prefix, request.path)
            qs = request.query_string
            redirect(target + ("?" + qs if qs else ""), 301 if request.method == "GET" else 307)
        return handler

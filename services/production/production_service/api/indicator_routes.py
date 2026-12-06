from bottle import response

from relowisa_shared.parameters import for_request
from relowisa_shared.platform import INDICATOR_VIEWS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, query_list
from relowisa_shared.web.responses import as_json

from ..presenters import indicator_view
from ..services.indicator_pages import DAILY_VIEWS, VIEW_AREAS, IndicatorQuery, base_path
from ..services.row_access import row_filter

TV_PATH = indicator_view.TV_PATH


def filters(view):
    return IndicatorQuery(view=view, months=tuple(query_list("month")), month=query("month"),
                          day_from=query("from"), day_to=query("to"), pdcl=tuple(query_list("pdcl")),
                          process=tuple(query_list("process")), mae=tuple(query_list("mae")),
                          days=frozenset(int(d) for d in query_list("day") if d.isdigit()))


class IndicatorRoutes:

    def __init__(self, pages, views):
        self.pages = pages
        self.views = views

    def register(self, app):
        app.route("/indicators", "GET", guarded("Indicators error")(self.production))
        app.route(TV_PATH, "GET", guarded("Indicators error")(self.tv))
        app.route(TV_PATH + "/stamp", "GET", self.tv_stamp)
        app.route("/indicators/<page>", "GET", guarded("Indicators error")(self.page))

    def page(self, page):
        if page == "confirmations":
            return self.confirmations()
        return self.production(page)

    def production(self, page=""):
        view = page if page in VIEW_AREAS else (query("view") if query("view") in VIEW_AREAS else "production")
        actor = context.actor()
        data = self.pages.build(filters(view), actor.today(), row_filter(actor, base_path(view)))
        return self.views.render("indicators", **indicator_view.page_context(data, INDICATOR_VIEWS, for_request()))

    def tv(self):
        view = query("view") if query("view") in DAILY_VIEWS else "production"
        actor = context.actor()
        today = actor.today()
        stamp = self.pages.stamp(today)
        wanted = IndicatorQuery(view=view, month=today.strftime("%Y-%m"), pdcl=tuple(query_list("pdcl")),
                                process=tuple(query_list("process")), mae=tuple(query_list("mae")))
        data = self.pages.build(wanted, today, row_filter(actor, TV_PATH))
        live = {"stamp": stamp, "stamp_url": TV_PATH + "/stamp", "now": actor.now(), "zone": actor.zone_name}
        return self.views.render("indicators_tv", **indicator_view.tv_context(data, INDICATOR_VIEWS, live,
                                                                              for_request()))

    def tv_stamp(self):
        response.set_header("Cache-Control", "no-store")
        try:
            return as_json({"stamp": self.pages.stamp(context.actor().today())})
        except Exception:
            return as_json({"stamp": ""}, 503)

    def confirmations(self):
        actor = context.actor()
        path = "/indicators/confirmations"
        data = self.pages.confirmations(filters("confirmations"), actor.today(), row_filter(actor, path))
        return self.views.render("indicators_conf", **indicator_view.confirmations_context(data, INDICATOR_VIEWS))

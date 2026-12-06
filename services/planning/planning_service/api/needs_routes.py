from functools import partial

from relowisa_shared.platform import INDICATOR_VIEWS
from relowisa_shared.web import charts, context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, query_list

from ..domain.needs_filters import NeedsFilters, valid_month
from ..presenters import needs_view


def needs_filters():
    return NeedsFilters(elements=tuple(query_list("element")), customers=tuple(query_list("customer")),
                        year=query("year"), month=valid_month(query("month")), text=query("q").strip(),
                        mp_text=query("mp").strip(), tn=query("tn"), planner=query("planner"))


class NeedsRoutes:

    def __init__(self, needs, views):
        self.needs = needs
        self.views = views

    def register(self, app):
        app.route("/indicators/requirements", "GET", guarded("Indicators error")(self.page))

    def page(self):
        actor = context.actor()
        filters = needs_filters()
        view = actor.departments
        built = self.needs.build(actor.user, query("page"), filters, actor.today(), view.controllers_with_blank(), view)
        variants = built.pop("variants")
        limits = needs_view.named_months(built.pop("limits"))
        settings = built.pop("settings")
        family = built["family"]
        return self.views.render(
            "indicators_needs", views=INDICATOR_VIEWS, view="requirements", data=variants["data"],
            disc_badges=bool(family and family["material_family"] == "DISCOS"), year=filters.year,
            month=filters.month, sel_element=list(filters.elements), sel_customer=list(filters.customers),
            q=filters.text, mp=filters.mp_text, tn=filters.tn, planner=filters.planner, num=needs_view.num,
            tipjson=charts.tip, col_tip=partial(needs_view.column_tip, raw=settings.raw_location),
            limit_months=limits, limit_tip=needs_view.limit_tip(limits), **needs_view.notes(settings),
            **needs_view.chart_values(built["page"], variants, settings), **built)

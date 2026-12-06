from relowisa_shared.parameters import for_request
from relowisa_shared.platform import INDICATOR_VIEWS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, query_list

from ..presenters import shift_view
from ..services.row_access import row_filter
from ..services.shift_simulator import ShiftQuery

PATH = shift_view.PATH


def filters():
    return ShiftQuery(first=query("from"), last=query("to"), pdcl=tuple(query_list("pdcl")),
                      process=tuple(query_list("process")), removed=tuple(query_list("remove")),
                      taken=tuple(query_list("take")), mode=query("absorb"), oee=query("oee"))


class ShiftRoutes:

    def __init__(self, simulator, views):
        self.simulator = simulator
        self.views = views

    def register(self, app):
        app.route(PATH, "GET", guarded("Indicators error")(self.page))

    def page(self):
        actor = context.actor()
        data = self.simulator.build(filters(), actor.today(), row_filter(actor, PATH))
        return self.views.render("indicators_shifts", **shift_view.page_context(data, INDICATOR_VIEWS, for_request()))

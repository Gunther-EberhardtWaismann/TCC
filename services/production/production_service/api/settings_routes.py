from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, query, to_int
from relowisa_shared.web.responses import fail, go

from ..domain import oee_sheet


class SettingsRoutes:

    def __init__(self, settings, views):
        self.settings = settings
        self.views = views

    def register(self, app):
        app.route("/oee/settings", "GET", guarded("OEE settings error")(self.page))
        app.route("/oee/settings", "POST", guarded("OEE settings error")(self.save))

    def page(self):
        machine_id = to_int(query("machine"))
        allowed = context.require().departments.machine_ids()
        if allowed is not None and machine_id and machine_id not in allowed:
            fail("You cannot open this page: it belongs to another department or product family.")
        data = self.settings.page(machine_id)
        if allowed is not None:
            data["machines"] = [m for m in data["machines"] if m["id"] in allowed]
        return self.views.render("oee_settings", categories=oee_sheet.CATEGORIES, shift_order=oee_sheet.SHIFT_ORDER,
                                 shift_names=oee_sheet.SHIFT_NAMES, **data)

    def save(self):
        machine_id = to_int(form("machine_id"))
        self.settings.act(form("action"), machine_id, form)
        go(f"/oee/settings?machine={machine_id}", "oee_settings_saved")

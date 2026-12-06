from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list
from relowisa_shared.web.responses import go


class MachineProcessRoutes:

    def __init__(self, catalog, views):
        self.catalog = catalog
        self.views = views

    def register(self, app):
        app.route("/admin/machine-processes", "GET", guarded("Administration error")(self.page))
        app.route("/admin/machine-processes", "POST", guarded("Administration error")(self.save))

    def page(self):
        return self.views.render("admin_machine_processes", tabs=ADMIN_TABS, tab="processes", **self.catalog.page())

    def save(self):
        values = {mae: (form(f"process:{mae}"), form(f"pdcl:{mae}")) for mae in dict.fromkeys(form_list("mae"))}
        actor = context.actor()
        self.catalog.save(values, actor.zone_name)
        go("/admin/machine-processes", "admin_saved")

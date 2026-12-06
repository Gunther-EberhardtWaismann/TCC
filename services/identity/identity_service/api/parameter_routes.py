from bottle import abort

from relowisa_shared.parameters import SECTION_BY_KEY
from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, query, to_int
from relowisa_shared.web.responses import go

PATH = "/admin/parameters"


def section_or_404(key):
    if key not in SECTION_BY_KEY:
        abort(404, "Section not found.")
    return key


class ParameterRoutes:

    def __init__(self, settings, views):
        self.settings = settings
        self.views = views

    def register(self, app):
        guard = guarded("Administration error")
        app.route(PATH, "GET", guard(self.overview))
        app.route(PATH + "/<key>", "GET", guard(self.section))
        app.route(PATH + "/<key>", "POST", guard(self.save))
        app.route(PATH + "/<key>/reset", "POST", guard(self.reset))

    def render(self, name, **values):
        return self.views.render(name, tabs=ADMIN_TABS, tab="parameters", path=PATH, **values)

    def overview(self):
        return self.render("admin_parameters", **self.settings.overview())

    def section(self, key):
        data = self.settings.page(section_or_404(key))
        data.update(saved=to_int(query("saved"), -1), reset=query("reset") == "1")
        return self.render("admin_parameter_section", **data)

    def save(self, key):
        section = SECTION_BY_KEY[section_or_404(key)]
        posted = {p.key: form(p.key.replace(".", "__")) for p in section.parameters}
        changed, problems, general = self.settings.save(key, posted)
        if changed is None:
            data = self.settings.page(key, posted, problems, general)
            data.update(saved=-1, reset=False)
            return self.render("admin_parameter_section", **data)
        go(f"{PATH}/{key}?saved={len(changed)}", "parameters_saved")

    def reset(self, key):
        self.settings.reset(section_or_404(key))
        go(f"{PATH}/{key}?reset=1", "parameters_reset")

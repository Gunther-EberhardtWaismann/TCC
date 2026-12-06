from urllib.parse import urlencode

from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, query
from relowisa_shared.web.responses import go

PATH = "/admin/finished-materials"


def codes_of(text):
    return [c for c in str(text or "").split(",") if c][:12]


def changes_of_query():
    if not query("saved"):
        return None
    try:
        gained, lost = max(0, int(query("gained") or 0)), max(0, int(query("lost") or 0))
    except ValueError:
        gained, lost = 0, 0
    return {"gained": gained, "lost": lost, "gained_codes": codes_of(query("gained_codes")),
            "lost_codes": codes_of(query("lost_codes"))}


class FinishedMaterialRoutes:

    def __init__(self, finished, views):
        self.finished = finished
        self.views = views

    def register(self, app):
        guard = guarded("Administration error")
        app.route(PATH, "GET", guard(self.page))
        app.route(PATH, "POST", guard(self.save))

    def render(self, values):
        return self.views.render("admin_finished_materials", tabs=ADMIN_TABS, tab="finished", path=PATH, **values)

    def page(self):
        values = self.finished.page(query("check"))
        values["changes"] = changes_of_query()
        return self.render(values)

    def save(self):
        posted = (form("prefixes"), form("strip_letters") == "1", form("patterns"), form("wip_words"), form("always"),
                  form("never"))
        result, problems = self.finished.save(posted)
        if problems:
            return self.render(self.finished.failed_page(posted, problems))
        go(PATH + "?" + urlencode({"saved": 1, "gained": result["gained"], "lost": result["lost"],
                                   "gained_codes": ",".join(result["gained_codes"]),
                                   "lost_codes": ",".join(result["lost_codes"])}), "finished_saved")

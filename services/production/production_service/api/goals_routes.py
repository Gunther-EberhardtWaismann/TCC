import traceback

from relowisa_shared.security.departments import DepartmentView
from relowisa_shared.security.importer import importer
from relowisa_shared.spreadsheets import read_upload
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.formatting import query_string
from relowisa_shared.web.forms import form, posted_value, query, to_int
from relowisa_shared.web.responses import go
from relowisa_shared.web.template_kit import can
from relowisa_shared.web.uploads import single_upload

from ..presenters import goals_view
from ..readers.goals_sheet import read_goals


def goals_url(process, year, month):
    return "/oee/goals" + query_string(process=process, year=year, month=month)


def import_view():
    ctx = context.require()
    return DepartmentView(ctx.policy, importer(ctx.user), ctx.scope, lambda: ctx.runtime.machine_codes(ctx))


class GoalsRoutes:

    def __init__(self, goals, journal, views):
        self.goals = goals
        self.journal = journal
        self.views = views

    def register(self, app):
        app.route("/oee/goals", "GET", guarded("Goals error")(self.page))
        app.route("/oee/goals", "POST", guarded("Goals error")(self.save))
        app.route("/oee/goals/import", "POST", guarded("Goals error")(self.import_goals))

    def render_page(self, process="", year=0, month=0, error=None):
        actor = context.actor()
        can_change = can("POST", "/oee/goals")
        today = actor.today()
        data = self.goals.page(context.require().departments, today, process, year, month, can_change)
        last_import = self.journal.last_successful("process_goals")
        return self.views.render("oee_goals", **goals_view.page_context(data, today, can_change, last_import, error))

    def page(self):
        return self.render_page(query("process"), to_int(query("year")), to_int(query("month")))

    def save(self):
        year, month = to_int(form("year")), to_int(form("month"))
        process = self.goals.save(context.require().departments, form("process"), year, month, posted_value)
        go(goals_url(process, year, month), "goals_saved")

    def import_goals(self):
        back = {"process": form("process"), "year": to_int(form("year")), "month": to_int(form("month"))}
        try:
            upload = single_upload("file")
        except ValueError as exc:
            return self.render_page(error=str(exc), **back)
        if upload is None:
            return self.render_page(error="Please choose an Excel file.", **back)
        actor = context.actor()
        try:
            result = self.goals.import_frame(read_goals(read_upload(upload)), import_view())
            self.journal.record("process_goals", upload.filename, result.rows, "ok", result.describe(),
                                actor.zone_name)
        except Exception as exc:
            traceback.print_exc()
            self.journal.record("process_goals", upload.filename, 0, "error", str(exc), actor.zone_name)
            text = str(exc)
            message = text if text.startswith(upload.filename) else f"{upload.filename}: {actor.translate(text)}"
            return self.render_page(error=message, **back)
        go(goals_url(back["process"], back["year"], back["month"]), "goals_imported")

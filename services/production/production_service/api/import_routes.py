import os
import traceback
from urllib.parse import quote

from bottle import redirect, response

from relowisa_shared.spreadsheets import read_upload
from relowisa_shared.web import context
from relowisa_shared.web.responses import XLSX, download, go
from relowisa_shared.web.uploads import saved_to_temp, single_upload

from ..readers import history_file
from ..readers.confirmations_sheet import read_confirmations
from ..readers.goals_sheet import read_goals
from ..services import import_templates
from .goals_routes import import_view

SQLITE = "application/vnd.sqlite3"


def back(message):
    redirect("/imports?error=" + quote(str(message)))


class ImportRoutes:

    def __init__(self, journal, history, goals, confirmations):
        self.journal = journal
        self.history = history
        self.goals = goals
        self.confirmations = confirmations

    def register(self, app):
        app.route("/imports/oee-history", "POST", self.oee_history)
        app.route("/imports/process-goals", "POST", self.process_goals)
        app.route("/imports/confirmations", "POST", self.confirmation_sheet)
        app.route("/imports/template/<kind>.<ext:re:xlsx|db>", "GET", self.template)

    @staticmethod
    def chosen(missing):
        try:
            upload = single_upload("file")
        except ValueError as exc:
            back(str(exc))
        if upload is None:
            back(missing)
        return upload

    def oee_history(self):
        upload = self.chosen("Please choose the SQLite file (.db) of the month.")
        if not upload.filename.lower().endswith(history_file.EXTENSIONS):
            back(f"{upload.filename}: the OEE history is loaded from the SQLite file (.db) of the month.")
        actor = context.actor()
        path = None
        try:
            path = saved_to_temp(upload, ".sqlite", "relowisa-oee-")
            result = self.history.load(path, upload.filename, actor.zone_name)
            self.journal.record("oee_history", upload.filename, result.rows, "ok", result.message, actor.zone_name)
        except Exception as exc:
            traceback.print_exc()
            self.journal.record("oee_history", upload.filename, 0, "error", str(exc), actor.zone_name)
            back(f"{upload.filename}: {exc}")
        finally:
            if path:
                os.unlink(path)
        go("/imports", "import_done")

    def sheet(self, kind, reader, saver):
        upload = self.chosen("Please choose an Excel file.")
        actor = context.actor()
        try:
            result = saver(reader(read_upload(upload)))
            self.journal.record(kind, upload.filename, result.rows, "ok", result.describe(), actor.zone_name)
        except Exception as exc:
            traceback.print_exc()
            self.journal.record(kind, upload.filename, 0, "error", str(exc), actor.zone_name)
            back(f"{upload.filename}: {exc}")
        go("/imports", "import_done")

    def process_goals(self):
        view = import_view()
        return self.sheet("process_goals", read_goals, lambda frame: self.goals.import_frame(frame, view))

    def confirmation_sheet(self):
        view = import_view()
        return self.sheet("confirmations", read_confirmations, lambda found: self.confirmations.save(found, view))

    @staticmethod
    def template(kind, ext):
        known = kind in import_templates.KINDS and import_templates.extension(kind) == ext
        data = import_templates.build(kind) if known else None
        if data is None:
            response.status = 404
            return "Unknown template."
        return download(data, import_templates.filename(kind), SQLITE if ext == "db" else XLSX)

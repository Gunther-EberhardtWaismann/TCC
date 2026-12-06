import traceback

from bottle import response

from relowisa_shared.spreadsheets import read_upload
from relowisa_shared.web import context
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import XLSX, download, go
from relowisa_shared.web.uploads import single_upload

from ..domain.import_hub import BY_KEY
from ..readers.stock_limits_sheet import limit_rows, read_limits
from ..services import import_templates
from .import_redirects import back_to_imports


class ImportRoutes:

    def __init__(self, hub, journal, views):
        self.hub = hub
        self.journal = journal
        self.views = views

    def register(self, app):
        app.route("/imports", "GET", self.page)
        app.route("/imports/stock-limits", "POST", self.stock_limits)
        app.route("/imports/template/<kind>.<ext:re:xlsx|db>", "GET", self.template)

    def page(self):
        ctx = context.require()
        allowed = {k for k in BY_KEY if ctx.policy.can_import(ctx.user, k)}
        error = query("error") or None
        try:
            data = self.hub.page(allowed)
        except Exception as exc:
            traceback.print_exc()
            data = {"groups": [], "last": {}, "last_ok": {}, "counts": {}, "log": [], "titles": {}, "months": [],
                    "exts": {}}
            error = f"Could not load the imports: {exc}"
        return self.views.render("imports", error=error, success=None, **data)

    def stock_limits(self):
        try:
            upload = single_upload("file")
        except ValueError as exc:
            back_to_imports(exc)
        if upload is None:
            back_to_imports("Please choose an Excel file.")
        stamp = context.actor().stamp()
        try:
            frame = read_limits(read_upload(upload))
            rows = self.hub.save_limits(limit_rows(frame))
            self.journal.record("stock_limits", upload.filename, rows, "ok", f"{len(frame)} materials", stamp)
        except Exception as exc:
            traceback.print_exc()
            self.journal.record("stock_limits", upload.filename, 0, "error", str(exc), stamp)
            back_to_imports(f"{upload.filename}: {exc}")
        go("/imports", "import_done")

    @staticmethod
    def template(kind, ext):
        data = import_templates.build(kind) if import_templates.extension(kind) == ext else None
        if data is None:
            response.status = 404
            return "Unknown template."
        return download(data, import_templates.filename(kind), XLSX)

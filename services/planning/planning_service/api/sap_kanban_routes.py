import io
import traceback

from bottle import request
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from relowisa_shared.parameters import for_request
from relowisa_shared.security.departments import DepartmentView
from relowisa_shared.security.importer import importer
from relowisa_shared.spreadsheets import EXCEL_EXTENSIONS, read_excel_fast
from relowisa_shared.web import context
from relowisa_shared.web.forms import query, to_int
from relowisa_shared.web.responses import XLSX, download, go

from ..domain import sap_kanban_compare as compare
from ..domain.sequencing_board import MONTHS
from ..readers import sap_kanban_sheets
from .import_redirects import back_to_imports


def chosen_month(today):
    month = query("month").zfill(2)
    return month if month in MONTHS else f"{today.month:02d}"


def filters():
    return query("verdict"), query("family"), query("area"), to_int(query("loop")), query("q")


def department_rows(rows, view):
    loops, fams = view.loops(), view.families()
    if loops is None:
        return rows
    return [r for r in rows if (r["loop"] in loops if r["loop"] else (r["family"] or "") in fams)]


class SapKanbanRoutes:

    def __init__(self, kanbans, journal, views):
        self.kanbans = kanbans
        self.journal = journal
        self.views = views

    def register(self, app):
        app.route("/sap-kanbans", "GET", self.page)
        app.route("/imports/pkhd", "POST", self.import_pkhd)
        app.route("/imports/pkps", "POST", self.import_pkps)
        app.route("/sap-kanbans/export.xlsx", "GET", self.export)

    @staticmethod
    def may_upload():
        ctx = context.require()
        return ctx.policy.can_import(ctx.user, "pkhd") or ctx.policy.can_import(ctx.user, "pkps")

    def page(self, error=None):
        try:
            return self.render(error)
        except Exception as exc:
            traceback.print_exc()
            return self.failed(exc)

    def render(self, error=None):
        actor = context.actor()
        month = chosen_month(actor.today())
        verdict, family, area, loop, text = filters()
        everything = query("all") == "1"
        chosen = everything or bool(verdict or family or area or loop or text)
        families, loops, areas = self.kanbans.options()
        families, loops = actor.allowed_options("family", families), actor.allowed_options("loop", loops)
        rows, warnings, shown, bom = [], [], [], {}
        most = int(for_request()["lists.sap_kanban_rows"])
        if chosen:
            scope = None if everything or verdict or area else self.kanbans.scope_loops(family, loop, text)
            rows, warnings = self.kanbans.rows(month, actor.today(), scope)
            rows = department_rows(rows, actor.departments)
            rows = compare.filter_rows(rows, "", family, loop, text, area)
            shown = compare.filter_rows(rows, verdict)
            bom = self.kanbans.bom_down([r["material"] for r in shown[:most]])
        success = "Kanbans of SAP loaded." if query("notice") == "import_done" else None
        return self.views.render(
            "sap_kanbans", chosen=chosen, everything=everything, bom=bom, rows=shown[:most], total=len(shown),
            summary=compare.summarize(rows), loaded=self.kanbans.loaded(), last_ok=self.journal.latest()[1],
            month=month, verdict=verdict, family=family, loop=loop, area=area, q=text, families=families,
            loops=loops, areas=areas, verdicts=compare.VERDICTS, tones=compare.VERDICT_TONE,
            status_names=compare.STATUS, warnings=warnings, error=error, success=success,
            upload_ok=self.may_upload())

    def failed(self, exc):
        return self.views.render(
            "sap_kanbans", chosen=True, everything=False, bom={}, rows=[], total=0, summary=compare.summarize([]),
            loaded={"pkhd": 0, "pkps": 0}, last_ok={}, month=chosen_month(context.actor().today()), verdict="",
            family="", loop=0, area="", q="", families=[], loops=[], areas=[], verdicts=compare.VERDICTS,
            tones=compare.VERDICT_TONE, status_names=compare.STATUS, warnings=[],
            error=f"Could not build the comparison: {exc}", success=None, upload_ok=False)

    def load(self, kind, reader, saver):
        back = request.forms.get("back") or "/imports"
        uploads = [u for u in request.files.getall("file") if u and u.filename]
        problem = None
        if len(uploads) != 1:
            problem = "Please choose one Excel file."
        elif not uploads[0].filename.lower().endswith(EXCEL_EXTENSIONS):
            problem = f"{uploads[0].filename}: only Excel files (.xlsx) are accepted."
        if not problem:
            upload, stamp = uploads[0], context.actor().stamp()
            try:
                view = DepartmentView(context.policy(), importer(context.user()))
                done, skipped, areas = saver(reader(read_excel_fast(upload.file)), view)
                self.journal.record(kind, upload.filename, done, "ok", compare.load_note(done, skipped, areas), stamp)
            except Exception as exc:
                traceback.print_exc()
                self.journal.record(kind, upload.filename, 0, "error", str(exc), stamp)
                problem = f"{upload.filename}: {exc}"
        if problem:
            if back == "/sap-kanbans":
                return self.page(error=problem)
            back_to_imports(problem)
        go("/sap-kanbans" if back == "/sap-kanbans" else "/imports", "import_done")

    def import_pkhd(self):
        return self.load("pkhd", sap_kanban_sheets.parse_pkhd, self.kanbans.save_pkhd)

    def import_pkps(self):
        return self.load("pkps", sap_kanban_sheets.read_pkps, self.kanbans.save_pkps)

    def export(self):
        actor = context.actor()
        verdict, family, area, loop, text = filters()
        scope = None if verdict or area else self.kanbans.scope_loops(family, loop, text)
        rows, _warnings = self.kanbans.rows(chosen_month(actor.today()), actor.today(), scope)
        shown = compare.filter_rows(department_rows(rows, actor.departments), verdict, family, loop, text, area)
        names = dict(compare.VERDICTS)
        bom = self.kanbans.bom_down([r["material"] for r in shown])
        wb = Workbook()
        ws = wb.active
        ws.title = "Kanbans in SAP"
        ws.append(list(compare.EXPORT_HEAD))
        for cell in ws[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="0A6ED1")
        for r in shown:
            ws.append(compare.export_line(r, bom, names))
        ws.freeze_panes = "A2"
        buffer = io.BytesIO()
        wb.save(buffer)
        return download(buffer.getvalue(), f"kanbans_sap_{actor.now():%Y%m%d}.xlsx", XLSX)

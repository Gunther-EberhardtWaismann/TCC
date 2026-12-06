import traceback

from relowisa_shared.parameters import for_request
from relowisa_shared.security.departments import DepartmentView
from relowisa_shared.security.importer import importer
from relowisa_shared.spreadsheets import read_excel_fast
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, query_list, to_int
from relowisa_shared.web.responses import go
from relowisa_shared.web.uploads import single_upload

from ..domain import line_notes, requirement_calendar, schedule_lines
from ..repositories.requirements_repository import REQUIREMENT_COLUMNS
from ..repositories.stock_repository import STOCK_COLUMNS
from ..services.department_imports import stock_sql
from .import_redirects import back_to_imports


def listing_request(columns, extra=None):
    actor = context.actor()
    order_by = query("order_by", "material").lower()
    order_dir = "DESC" if query("order_dir").upper() == "DESC" else "ASC"
    filters = {c: query(c).upper() for c in columns}
    scope = actor.scope_sql(requirement_calendar.scope_columns(columns))
    if extra is not None:
        more_sql, more_args = extra(actor.departments)
        scope = (scope[0] + more_sql, list(scope[1]) + list(more_args))
    return max(1, to_int(query("page"), 1)), filters, order_by, order_dir, scope


def chosen_period(today):
    return requirement_calendar.period(to_int(query("year"), today.year), to_int(query("month"), today.month), today)


class SapRoutes:

    def __init__(self, listings, extracts, calendar, journal, notes, views):
        self.listings = listings
        self.extracts = extracts
        self.calendar = calendar
        self.journal = journal
        self.notes = notes
        self.views = views

    def register(self, app):
        app.route("/stock", "GET", self.stock)
        app.route("/stock/import", "POST", self.stock_import)
        app.route("/requirements", "GET", self.requirements)
        app.route("/requirements/import", "POST", self.requirements_import)
        app.route("/requirements-calendar", "GET", self.requirements_calendar)
        app.route("/timeline", "GET", self.timeline)

    def stock(self):
        try:
            found = self.listings.stock(listing_request(STOCK_COLUMNS, lambda view: stock_sql(view, "material")))
            return self.views.render("stock", labels=requirement_calendar.STOCK_LABELS, error=None, success=None,
                                     **found)
        except Exception as exc:
            traceback.print_exc()
            return self.views.render("stock", labels=requirement_calendar.STOCK_LABELS, rows=[], page=1, pages=0,
                                     total=0, filters={}, order_by="material", order_dir="ASC",
                                     error=f"Could not load the stock: {exc}", success=None)

    def requirements(self):
        try:
            found = self.listings.requirements(listing_request(REQUIREMENT_COLUMNS))
            return self.views.render("requirements", labels=requirement_calendar.REQUIREMENT_LABELS, error=None,
                                     success=None, **found)
        except Exception as exc:
            traceback.print_exc()
            return self.views.render("requirements", labels=requirement_calendar.REQUIREMENT_LABELS, rows=[], page=1,
                                     pages=0, total=0, filters={}, order_by="material", order_dir="ASC",
                                     error=f"Could not load the requirements: {exc}", success=None)

    def finish(self, kind, file_name, rows, error=None, success=None):
        self.journal.record(kind, file_name, rows, "error" if error else "ok", error or success,
                            context.actor().stamp())
        if error:
            back_to_imports(error)
        go("/imports", "import_done")

    def upload(self, kind):
        try:
            upload = single_upload("file")
        except ValueError as exc:
            self.finish(kind, "", 0, error=str(exc))
        if upload is None:
            self.finish(kind, "", 0, error="No file received. Please choose an Excel file.")
        if not upload.filename.lower().endswith(".xlsx"):
            self.finish(kind, upload.filename, 0, error="Invalid format. Only Excel files (.xlsx) are accepted.")
        return upload

    def run_import(self, kind, work):
        upload = self.upload(kind)
        try:
            frame = read_excel_fast(upload.file).dropna(how="all")
            count, message = work(frame)
        except ValueError as exc:
            return self.finish(kind, upload.filename, 0, error=str(exc))
        except Exception as exc:
            traceback.print_exc()
            return self.finish(kind, upload.filename, 0, error=f"Processing failed: {exc}")
        return self.finish(kind, upload.filename, count, success=message)

    @staticmethod
    def import_view():
        return DepartmentView(context.policy(), importer(context.user()))

    def stock_import(self):
        view = self.import_view()
        return self.run_import("stock", lambda frame: self.extracts.import_stock(frame, view))

    def requirements_import(self):
        view, now = self.import_view(), context.actor().now()
        return self.run_import("requirements", lambda frame: self.extracts.import_requirements(frame, view, now))

    @guarded("Requirements calendar")
    def requirements_calendar(self):
        controller = query("mrp_controller").upper()
        locations = [s.upper() for s in query_list("storage_location")]
        elements = query_list("mrp_element")
        year, month = chosen_period(context.actor().today())
        by_day = self.calendar.by_day(controller, f"{year}-{month:02d}", locations, elements) if controller else {}
        options, controllers = self.calendar.options(context.require().departments.controllers_with_blank())
        return self.views.render("requirements_calendar", weeks=requirement_calendar.weeks_of(year, month),
                                 by_day=by_day, controller=controller, locations=locations, elements=elements,
                                 year=year, month=month, options=options, controllers=controllers)

    @guarded("Timeline")
    def timeline(self):
        controller = query("mrp_controller").upper()
        locations = [s.upper() for s in query_list("storage_location")]
        default_elements = list(schedule_lines.demand_elements(for_request()))
        elements = query_list("mrp_element") or default_elements
        customers = [c.upper() for c in query_list("customer")]
        year, month = chosen_period(context.actor().today())
        by_date = (self.calendar.finished_by_day(controller, f"{year}-{month:02d}", locations, elements, customers)
                   if controller else {})
        options, controllers = self.calendar.options(context.require().departments.controllers_with_blank())
        grid = requirement_calendar.timeline(by_date, year, month)
        return self.views.render("timeline", controller=controller, locations=locations, elements=elements,
                                 customers=customers, processes=[], year=year, month=month, options=options,
                                 controllers=controllers, default_elements=default_elements,
                                 note_counts=self.notes.counts(list(grid["grid"])), note_key=line_notes.count_key,
                                 reasons=line_notes.REASONS, **grid)

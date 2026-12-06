import traceback

from ..domain import requirement_calendar
from ..readers import sap_extracts
from .department_imports import scope_name


class SapExtracts:

    def __init__(self, database, demand, nominal, imports):
        self.database = database
        self.imports = imports
        self.demand = demand
        self.nominal = nominal

    def import_stock(self, frame, view):
        rows = sap_extracts.read_stock(frame)
        with self.database.writing() as conn:
            count, left_out = self.imports.stock(conn, rows, view)
        return count, requirement_calendar.stock_message(count, left_out, scope_name(view))

    def import_requirements(self, frame, view, now):
        found = sap_extracts.read_requirements(frame)
        rows = sap_extracts.requirement_rows(found)
        texts = None if view.user.admin else sap_extracts.requirement_texts(found)
        with self.database.writing() as conn:
            count, left_out = self.imports.requirements(conn, rows, view, texts)
        try:
            self.nominal.update()
        except Exception:
            traceback.print_exc()
        try:
            extra = requirement_calendar.demand_note(self.demand.sync(None, now))
        except Exception as exc:
            traceback.print_exc()
            extra = f" The demand of the materials could not be refreshed: {exc}"
        return count, requirement_calendar.requirements_message(count, left_out, extra, scope_name(view))

from relowisa_shared.parameters import FIXED

from ..domain import fact_building, oee_sheet
from ..repositories import areas_repository, history_repository, machines_repository, materials_repository, sheets_repository


class FactCollector:

    def __init__(self, database, catalog, parameters=FIXED):
        self.database = database
        self.catalog = catalog
        self.parameters = parameters

    def assembly_words(self):
        return self.parameters.current()["oee.assembly_words"]

    def area_maps(self, conn):
        links = self.catalog.links()
        codes = machines_repository.codes_by_id(conn) if links else {}
        return fact_building.area_maps(areas_repository.machine_links(conn), links, codes)

    def months(self, conn):
        def read():
            found = set(history_repository.months_with_data(conn)) | set(sheets_repository.months(conn))
            return sorted(found, reverse=True)
        return list(self.database.memo("indicators.months", ("oee_history", "oee_sheets"), read))

    def collect(self, conn, first, last):
        by_machine, _by_name = self.area_maps(conn)
        sheets = sheets_repository.between_with_codes(conn, first, last)
        saved = sheets_repository.saved_rows(conn, [s["id"] for s in sheets]) if sheets else {}
        made = {}
        for sheet in sheets:
            made.setdefault(sheet["machine_id"], []).extend(oee_sheet.item_materials(saved.get(sheet["id"], [])))
        tcs = materials_repository.cycle_times_by_machine(conn, made) if saved else {}
        facts, covered = [], set()
        for sheet in sheets:
            rows = saved.get(sheet["id"], [])
            for row in rows:
                oee_sheet.calc_row(row, tcs.get(sheet["machine_id"], {}))
            area, pdcl = by_machine.get(sheet["machine_id"], ("", ""))
            found = fact_building.sheet_facts(sheet, oee_sheet.ordered(rows), area, pdcl)
            if found:
                covered.add((str(sheet["code"]), sheet["work_date"]))
            facts.extend(found)
        facts.extend(fact_building.history_facts(history_repository.facts_between(conn, first, last), covered))
        return fact_building.finish(facts, self.catalog.links(), self.assembly_words())

    def day_totals(self, conn, first, last):
        history = self.database.memo(f"indicators.history:{first}:{last}", ("oee_history",),
                                     lambda: history_repository.sums_between(conn, first, last))
        by_machine, _by_name = self.area_maps(conn)
        sheets = {}
        for sheet_id, machine_id, work_date, process, code in sheets_repository.with_data_between(conn, first, last):
            area, pdcl = by_machine.get(machine_id, ("", ""))
            sheets[sheet_id] = {"day": work_date, "mae": str(code), "process": process or area, "pdcl": pdcl,
                                "good": 0.0, "nc": 0.0}
        if sheets:
            for sheet_id, good, scrap in sheets_repository.item_sums_between(conn, first, last):
                if sheet_id in sheets:
                    sheets[sheet_id]["good"] += float(good or 0)
                    sheets[sheet_id]["nc"] += float(scrap or 0)
        return fact_building.day_total_rows(history, list(sheets.values()), self.catalog.links(),
                                            self.assembly_words())

    def collect_now(self, first, last):
        with self.database.reading() as conn:
            return self.collect(conn, first, last)

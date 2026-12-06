import sqlite3

from relowisa_shared.parameters import FIXED

from ..domain import sap_kanban_compare
from ..readers import sap_kanban_sheets
from ..repositories import sap_kanban_repository
from ..repositories.batches import sorted_blocks
from .department_imports import MaterialDepartments


class SapKanbans:

    def __init__(self, database, calculator, relations, areas, parameters=FIXED):
        self.database = database
        self.calculator = calculator
        self.relations = relations
        self.areas = areas
        self.parameters = parameters

    def loaded(self):
        return self.database.safe_read(sap_kanban_repository.counts, {"pkhd": 0, "pkps": 0})

    def options(self):
        with self.database.reading() as conn:
            return (sap_kanban_repository.family_names(conn), sap_kanban_repository.loop_numbers(conn),
                    sap_kanban_repository.supply_areas(conn))

    def scope_loops(self, family="", loop=0, text=""):
        if loop:
            return [loop]
        found = None
        with self.database.reading() as conn:
            if family:
                found = sap_kanban_repository.family_loops(conn, family)
            if text:
                hits = sap_kanban_repository.text_loops(conn, f"%{text.strip().upper()}%")
                found = hits if found is None else found & hits
        return None if found is None else sorted(found)

    def sap(self):
        try:
            with self.database.reading() as conn:
                return sap_kanban_compare.sap_entries(sap_kanban_repository.cycles(conn),
                                                      sap_kanban_repository.container_counts(conn))
        except sqlite3.OperationalError:
            return {}

    def rows(self, month, today, loops=None):
        if loops is None:
            with self.database.reading() as conn:
                loops = sap_kanban_repository.loop_numbers(conn)
        by_loop, warnings = self.calculator.calculate_loops(month, today, loops)
        results = [r for number in loops for r in by_loop.get(number, [])]
        with self.database.reading() as conn:
            info = sap_kanban_repository.material_info(conn)
        rows = sap_kanban_compare.compare(results, self.sap(), info)
        return sap_kanban_compare.with_families(rows, info), warnings

    def bom_down(self, materials):
        roots = sorted({m for m in (materials or []) if m})
        if not roots:
            return {}
        values = self.parameters.current()
        depth, most = int(values["sap.down_depth"]), int(values["sap.down_items"])
        try:
            with self.database.reading() as conn:
                children, frontier, known = {}, set(roots), set(roots)
                for _depth in range(depth):
                    wanted = sorted(m for m in frontier if m not in children)
                    if not wanted:
                        break
                    for m in wanted:
                        children[m] = []
                    for block in sorted_blocks(wanted):
                        for rel in self.relations.relations(conn, parents=block, md04=True):
                            children.setdefault(rel["parent_material"], []).append(rel)
                    frontier = {rel["component"] for m in wanted for rel in children.get(m, [])} - known
                    known |= frontier
                components = known - set(roots) | {rel["component"] for rels in children.values() for rel in rels}
                routed = sap_kanban_repository.routed(conn, components)
                descriptions = sap_kanban_repository.descriptions(conn, routed) if routed else {}
        except sqlite3.Error:
            return {}
        if not routed:
            return {}
        return sap_kanban_compare.walk_down(roots, children, routed, descriptions, (most, depth))

    @staticmethod
    def allowed(conn, view, extra=()):
        user = view.user
        if user.admin:
            return None
        mine = sap_kanban_repository.family_materials(conn, user.families)
        if user.managed_departments:
            departments = MaterialDepartments(conn, view.policy)
            known = set(departments.registered) | set(departments.md04) | {str(code or "").strip() for code in extra}
            known |= {str(matnr or "").strip() for _pknum, matnr in sap_kanban_repository.cycle_owners(conn)}
            mine |= {code for code in known if code and departments.of(code) in user.managed_departments}
        return mine

    def save_pkhd(self, frame, view):
        cycles = sap_kanban_sheets.kanban_cycles(frame, self.parameters.current()["sap.kanban_categories"])
        with self.database.writing() as conn:
            allowed = self.allowed(conn, view, cycles["matnr"].tolist())
            keep = cycles if allowed is None else cycles[cycles["matnr"].isin(allowed)]
            sap_kanban_repository.replace_pkhd(conn, sap_kanban_sheets.PKHD_COLUMNS,
                                               sap_kanban_sheets.records(keep, sap_kanban_sheets.PKHD_COLUMNS), allowed)
            areas = self.areas.save_cycles(conn, frame, allowed)
        return len(keep), len(cycles) - len(keep), areas

    def save_pkps(self, frame, view):
        with self.database.writing() as conn:
            allowed = self.allowed(conn, view)
            mine = None
            keep = frame
            if allowed is not None:
                mine = {pknum for pknum, matnr in sap_kanban_repository.cycle_owners(conn) if matnr in allowed}
                keep = frame[frame["pknum"].isin(mine)]
            sap_kanban_repository.replace_pkps(conn, sap_kanban_sheets.PKPS_COLUMNS,
                                               sap_kanban_sheets.records(keep, sap_kanban_sheets.PKPS_COLUMNS), mine)
        return len(keep), len(frame) - len(keep), None

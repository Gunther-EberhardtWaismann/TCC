from relowisa_shared.parameters import FIXED

from ..domain import npk
from ..domain.errors import PlanningError
from ..domain.nominal_sizes import size_choice, sizes_of
from ..repositories import npk_repository


class NpkRules:

    def __init__(self, database, discs, parameters=FIXED):
        self.database = database
        self.discs = discs
        self.parameters = parameters

    def subcategories_of(self, rows):
        return npk.subcategories_of(rows, self.discs.classification(), self.discs.words())

    def preview(self):
        with self.database.reading() as conn:
            rules = npk_repository.rules(conn)
            rows = npk_repository.materials(conn)
        return rules, npk.preview_rows(rules, rows, self.subcategories_of(rows))

    def apply(self):
        with self.database.reading() as conn:
            if not npk_repository.any_rule(conn):
                return 0
        _rules, rows = self.preview()
        found = npk.changes(rows)
        if found:
            with self.database.writing() as conn:
                npk_repository.apply_changes(conn, found)
            print(f"NPK rules: NPK and lot size of {len(found)} materials updated")
        return len(found)

    def delete(self, family, rule_id):
        with self.database.writing() as conn:
            npk_repository.delete_rule(conn, rule_id, family)
        return self.apply()

    def save(self, family, values, stamp):
        size = size_choice(values["nominal_size"], sizes_of(self.parameters.current()))
        sub = npk.subcategory_choice(family, values["subcategory"])
        npk_value, lot = values["npk"], values["lot_size"]
        if npk_value < 1 or lot < 1:
            raise PlanningError("npk")
        if lot < npk_value:
            raise PlanningError("lot")
        with self.database.writing() as conn:
            if values["id"]:
                npk_repository.delete_rule(conn, values["id"], family)
            npk_repository.save_rule(conn, family, size, sub, npk_value, lot, stamp)
        return self.apply()

    def page(self, family, visible=None):
        rules, rows = self.preview()
        if visible is not None:
            rules = [r for r in rules if r["family"] in visible]
            rows = [r for r in rows if r["family"] in visible]
        covered, per_family = npk.coverage(rows)
        shown = sorted((r for r in rows if not family or r["family"] == family),
                       key=lambda r: (r["family"], r["nominal_size"] or 0, r["subcategory"], r["material"]))
        return {"rules": [r for r in rules if not family or r["family"] == family], "covered": covered,
                "per_family": per_family, "shown": shown}

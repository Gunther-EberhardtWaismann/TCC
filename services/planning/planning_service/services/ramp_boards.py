from relowisa_shared import families
from relowisa_shared.parameters import FIXED

from ..domain import ramp_board
from ..domain.errors import PlanningError
from ..repositories import board_repository, devices_repository, loops_repository, npk_repository, sequencing_repository
from ..repositories.allocation_repository import machine_sizes


class RampBoards:

    def __init__(self, database, npk_rules, parameters=FIXED):
        self.database = database
        self.npk = npk_rules
        self.parameters = parameters

    def shape(self):
        return ramp_board.shape_of(self.parameters.current())

    def load(self, family, month):
        with self.database.reading() as conn:
            text = board_repository.layout(conn, family, month)
        return ramp_board.parse_layout(text) if text else None

    def rules(self, family, loops):
        with self.database.reading() as conn:
            sizes, tags = machine_sizes(conn), npk_repository.machine_tags(conn)
            out = {loop: ramp_board.loop_rule(board_repository.first_machine(conn, loop), sizes, tags, loop)
                   for loop in loops}
            device_list = devices_repository.load(conn)
        return {"loops": out, "devices": [d for d in device_list if d["family"] == family]}

    def facts(self, materials):
        codes = [m for m in set(materials) if m]
        with self.database.reading() as conn:
            sizes = sequencing_repository.nominal_sizes(conn, codes)
            rows = sequencing_repository.material_rows(conn, codes) if codes else []
        subs = self.npk.subcategories_of(rows) if rows else {}
        return {m: (sizes.get(m), subs.get(m, frozenset())) for m in codes}

    def own_loops(self, family):
        with self.database.reading() as conn:
            return {number for number, fam in loops_repository.family_by_number(conn).items()
                    if families.normalize(fam) == family}

    def save(self, data, stamp):
        family = families.normalize(data.get("family"))
        month = str(data.get("month", "")).zfill(2)
        ramps, mailbox = ramp_board.parse_ramps(data)
        if not family or ramps is None or not (month.isdigit() and 1 <= int(month) <= 12):
            raise PlanningError("Invalid arrangement.")
        problem = ramp_board.layout_problem(ramps, mailbox, self.own_loops(family), self.shape())
        if problem:
            raise PlanningError(problem)
        rules = self.rules(family, list(ramps))
        facts = self.facts([ramp_board.material_of(k) for boxes in ramps.values() for box in boxes for k in box])
        problems = ramp_board.check_board(rules, ramps, facts)
        if problems:
            return problems
        with self.database.writing() as conn:
            board_repository.save(conn, family, month, ramp_board.layout_text(ramps, mailbox), stamp)
        return []

    def reset(self, data):
        family, month = families.normalize(data.get("family")), str(data.get("month", "")).zfill(2)
        if not family or not month.isdigit():
            raise PlanningError("Invalid arrangement.")
        with self.database.writing() as conn:
            board_repository.reset(conn, family, month)

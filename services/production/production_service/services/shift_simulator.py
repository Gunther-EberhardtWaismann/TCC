import re
from dataclasses import dataclass
from types import MappingProxyType

from relowisa_shared.parameters import FIXED

from ..domain import indicator_measures as measures
from ..domain import shift_simulation as simulation
from ..repositories import demand_repository, goals_repository, machines_repository, materials_repository
from .indicator_pages import TV_TABLES
from .row_access import only

MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
RECORD_TABLES = TV_TABLES


@dataclass(frozen=True)
class ShiftQuery:
    first: str = ""
    last: str = ""
    pdcl: tuple = ()
    process: tuple = ()
    removed: tuple = ()
    taken: tuple = ()
    mode: str = "others"
    oee: str = ""


def reference_override(text):
    try:
        value = float(str(text or "").strip().replace(",", "."))
    except ValueError:
        return None, ""
    if not 1 <= value <= 100:
        return None, ""
    return value / 100, ("%g" % value)


def shown_keys(processes, flag):
    found = {(r["mae"], r["shift"]) for p in processes for r in p["rows"] if r[flag]}
    return tuple(sorted(found, key=lambda k: (measures.by_code(k[0]), simulation.rank(k[1]))))


class ShiftSimulator:

    def __init__(self, database, collector, parameters=FIXED):
        self.database = database
        self.collector = collector
        self.parameters = parameters

    def settings(self):
        values = self.parameters.current()
        return int(values["shifts.months"]), float(values["shifts.reference_oee"]) / 100

    def period(self, q, today, count):
        first, last = simulation.default_months(today, count)
        chosen_first = q.first if MONTH.match(q.first or "") else first
        chosen_last = q.last if MONTH.match(q.last or "") else last
        months = simulation.span(chosen_first, chosen_last)
        return months, (first, last)

    def cycles(self, conn):
        return self.database.memo("shifts.cycles", RECORD_TABLES, lambda: simulation.Cycles(
            MappingProxyType(materials_repository.machine_cycle_times(conn)),
            MappingProxyType(materials_repository.general_cycle_times(conn))))

    def records(self, conn, day_from, day_to, cycles):
        return self.database.memo("shifts.records", RECORD_TABLES,
                                  lambda: simulation.records(self.collector.collect(conn, day_from, day_to), cycles),
                                  (day_from, day_to))

    def build(self, q, today, ok):
        count, limit = self.settings()
        months, defaults = self.period(q, today, count)
        day_from = months[0] + "-01"
        day_to = measures.month_range(months[-1])[1].isoformat()
        override, override_text = reference_override(q.oee)
        mode = q.mode if q.mode in simulation.MODES else simulation.MODES[0]
        removed = simulation.removal_keys(q.removed)
        chosen = simulation.removal_keys(q.taken)
        with self.database.reading() as conn:
            available = self.collector.months(conn)
            cycles = self.cycles(conn)
            every = only(list(self.records(conn, day_from, day_to, cycles)), ok)
            goal_rows = goals_repository.between(conn, day_from, day_to)
            metas = machines_repository.oee_targets(conn)
            demand_rows = demand_repository.between(conn, months[0], months[-1])
            homes = materials_repository.registered_machines(conn)
        choices, pdcl, process, _mae = measures.narrow(every, q.pdcl, q.process)
        rows = measures.filter_facts(every, pdcl, process)
        processes, demand_months = simulation.simulate(
            rows, removed, mode, lambda row: simulation.reference(row, metas, limit, override), goal_rows,
            measures.days_between(day_from, day_to), demand_rows, homes, chosen, cycles)
        return {"months": sorted(set(available) | set(months) | set(defaults), reverse=True), "first": months[0],
                "last": months[-1], "defaults": defaults, "count": count, "choices": choices, "sel_pdcl": pdcl,
                "sel_process": process, "removed": shown_keys(processes, "removed"),
                "taken": shown_keys(processes, "chosen"), "mode": mode, "oee": override_text, "limit": limit,
                "processes": processes, "demand_months": tuple(sorted(demand_months)), "today": today.isoformat()}

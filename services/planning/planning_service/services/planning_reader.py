import sqlite3
from types import MappingProxyType

from ..domain import calendar_rules, oee_overlay
from ..repositories import (
    calendar_repository,
    cycle_times_repository,
    finished_repository,
    machines_repository,
    materials_repository,
    parameters_repository,
    settings_repository,
)

EMPTY_CAPACITY = MappingProxyType({"pot_total": 0, "effective_pot_total": 0, "pot_days": 0, "avg_daily_pot": 0,
                  "avg_daily_effective_pot": 0, "effective_capacity": 0, "machine_count": 0})


class PlanningReader:

    def __init__(self, conn, oee):
        self.conn = conn
        self.oee = oee

    def machines(self, loop_num=None):
        return machines_repository.active(self.conn, loop_num)

    def machine(self, machine_id):
        return machines_repository.by_id(self.conn, machine_id)

    def with_oee(self, row, machine_code):
        try:
            return oee_overlay.overlay(row, self.oee.machine_stats(machine_code))
        except (TypeError, ValueError, KeyError):
            return row

    def parameters(self, machine_id, loop_num, month):
        row = parameters_repository.find(self.conn, machine_id, loop_num, month)
        if not row:
            return row
        machine = self.machine(machine_id)
        return self.with_oee(row, machine["code"] if machine else "")

    def all_parameters(self):
        return [self.with_oee(r, r["machine_code"]) for r in parameters_repository.all_with_codes(self.conn)]

    def pot_days(self, machine_id, loop_num, month):
        return calendar_repository.pot_days(self.conn, machine_id, loop_num, month)

    def monthly_pot(self, machine_id, loop_num, month):
        return calendar_rules.monthly_pot(self.pot_days(machine_id, loop_num, month))

    def loop_capacity(self, loop_num, month):
        machines = self.machines(loop_num)
        if not machines:
            return dict(EMPTY_CAPACITY)
        pot_total = effective_total = 0.0
        pot_days = 0
        for machine in machines:
            params = self.parameters(machine["id"], loop_num, month)
            if not params:
                continue
            pot = self.monthly_pot(machine["id"], loop_num, month)
            pot_total += pot["pot_total"]
            effective_total += pot["pot_total"] * (params.get("oee_without_setup") or 0)
            pot_days = max(pot_days, pot["pot_days"])
        return {"pot_total": pot_total, "effective_pot_total": effective_total, "pot_days": pot_days,
                "avg_daily_pot": pot_total / pot_days if pot_days else 0,
                "avg_daily_effective_pot": effective_total / pot_days if pot_days else 0,
                "effective_capacity": effective_total, "machine_count": len(machines)}

    def machine_capacity(self, machine_id, loop_num, month, params):
        capacity = self.monthly_pot(machine_id, loop_num, month)
        oee = params.get("oee_without_setup") or 0
        capacity["avg_daily_pot"] = capacity.get("pot_average", 0)
        capacity["effective_pot_total"] = capacity["pot_total"] * oee
        capacity["avg_daily_effective_pot"] = (capacity["effective_pot_total"] / capacity["pot_days"]
                                               if capacity["pot_days"] > 0 else 0)
        return capacity

    def materials_by_machine(self, machine_id):
        return materials_repository.by_machine(self.conn, machine_id)

    def materials_by_loop(self, loop_num):
        return materials_repository.by_loop(self.conn, loop_num)

    def materials_by_codes(self, codes):
        return materials_repository.by_codes(self.conn, codes)

    def machine_codes(self):
        return machines_repository.codes(self.conn)

    def machine_cycle_times(self):
        return cycle_times_repository.by_material(self.conn)

    def finished_rule(self):
        return finished_repository.rule(self.conn)

    def setting(self, key, default):
        try:
            return settings_repository.get(self.conn, key, default)
        except sqlite3.Error:
            return default

import traceback

from relowisa_shared.parameters import FIXED

from ..domain import calendar_rules, kanban_math, oee_overlay
from ..repositories import calendar_repository, machines_repository, parameters_repository


class CapacityParameters:

    def __init__(self, database, oee, parameters=FIXED):
        self.database = database
        self.oee = oee
        self.parameters = parameters

    def values(self):
        return self.parameters.current()

    def fallback_oee(self):
        return float(self.values()["kanban.oee_percent"]) / 100

    def display_rule(self):
        return self.fallback_oee(), int(self.values()["oee.stats_months"])

    def proposed(self):
        values = self.values()
        return dict(kanban_math.proposed_times(values), pot_days=int(values["kanban.new_pot_days"]))

    def overlay(self, row):
        try:
            return oee_overlay.overlay(row, self.oee.machine_stats(row.get("machine_code")))
        except (TypeError, ValueError, KeyError):
            return row

    def listing(self, scope):
        with self.database.reading() as conn:
            rows = parameters_repository.with_codes(conn, scope)
        return [self.overlay(r) for r in rows]

    def by_id(self, parameter_id):
        with self.database.reading() as conn:
            return parameters_repository.by_id(conn, parameter_id)

    def machines_for(self, view):
        with self.database.reading() as conn:
            rows = machines_repository.choices(conn)
        return [r for r in rows if view.can_edit_machine(r["id"])]

    def all_stats(self):
        try:
            return self.oee.stats()
        except Exception:
            traceback.print_exc()
            return {}

    def base_oee(self):
        with self.database.reading() as conn:
            return machines_repository.base_oee(conn)

    def compiled(self, conn, machine_id, current=None):
        machine = machines_repository.code_and_oee(conn, machine_id)
        return oee_overlay.compiled(self.oee.machine_stats(machine.get("code")), machine, current,
                                    self.fallback_oee())

    def existing_id(self, data):
        with self.database.reading() as conn:
            found = parameters_repository.find(conn, data["machine_id"], data["loop_num"], data["evaluation_month"])
        return found["id"] if found else None

    def create(self, data, typed_days, typed_total, stamp):
        with self.database.writing() as conn:
            calendar_pot = calendar_repository.producing_days(conn, data["machine_id"], data["loop_num"],
                                                              data["evaluation_month"])
            if calendar_pot:
                data["pot_days"], data["pot_total"] = calendar_pot
            else:
                values = self.values()
                minutes = (machines_repository.nominal_minutes(conn, data["machine_id"])
                           or int(values["kanban.nominal_minutes"]))
                data["pot_days"] = typed_days or int(values["kanban.new_pot_days"])
                data["pot_total"] = typed_total or data["pot_days"] * minutes
            data.update(self.compiled(conn, data["machine_id"]))
            data["updated_at"] = stamp
            data["created_at"] = stamp[:19]
            parameters_repository.insert(conn, data)

    def update(self, parameter_id, data, stamp):
        with self.database.writing() as conn:
            calendar_pot = calendar_repository.producing_days(conn, data["machine_id"], data["loop_num"],
                                                              data["evaluation_month"])
            current = parameters_repository.stored_pot(conn, parameter_id)
            data["pot_days"], data["pot_total"] = calendar_pot or (current.get("pot_days", 0),
                                                                   current.get("pot_total", 0))
            data.update(self.compiled(conn, data["machine_id"], current))
            data["updated_at"] = stamp
            parameters_repository.update(conn, parameter_id, data)

    def delete(self, parameter_id):
        with self.database.writing() as conn:
            parameters_repository.delete(conn, parameter_id)

    def calendar(self, machine_id, loop_num, month, today):
        with self.database.writing() as conn:
            machine = machines_repository.by_id(conn, machine_id)
            if not machine:
                return None
            year, number = calendar_rules.parse_evaluation_month(month, today.year)
            holidays = calendar_repository.holidays(conn, year)
            days = calendar_repository.pot_days(conn, machine_id, loop_num, month)
            if not days:
                nominal = machine.get("nominal_capacity_minutes") or int(self.values()["kanban.nominal_minutes"])
                rows = calendar_rules.calendar_rows(year, number, {h["date"] for h in holidays}, nominal)
                calendar_repository.insert_days(conn, machine_id, loop_num, month, rows)
                days = calendar_repository.pot_days(conn, machine_id, loop_num, month)
        return {"machine": machine, "days": days, "holidays": {h["date"]: h["description"] for h in holidays}}

    def save_calendar(self, machine_id, loop_num, month, days, stamp):
        with self.database.writing() as conn:
            for day, weekday, produce, minutes in days:
                calendar_repository.save_day(conn, machine_id, loop_num, month, day, weekday, produce,
                                             minutes if produce else 0)
            pot = calendar_rules.monthly_pot(calendar_repository.pot_days(conn, machine_id, loop_num, month))
            existing = parameters_repository.find(conn, machine_id, loop_num, month)
            if existing:
                parameters_repository.set_pot(conn, existing["id"], pot["pot_days"], pot["pot_total"], stamp)
                return
            values = self.compiled(conn, machine_id)
            parameters_repository.insert(conn, {
                "machine_id": machine_id, "loop_num": loop_num, "evaluation_month": month,
                "pot_days": pot["pot_days"], "pot_total": pot["pot_total"],
                "oee_without_setup": values["oee_without_setup"], "max_pull": values["max_pull"],
                **kanban_math.proposed_times(self.values()), "updated_at": stamp, "created_at": stamp[:19]})

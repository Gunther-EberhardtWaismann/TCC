from relowisa_shared.parameters import FIXED

from ..domain import schedule_lines
from ..repositories import finished_repository, schedule_repository, stock_repository


class ScheduleService:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def values(self):
        return self.parameters.current()

    def controllers(self):
        elements = schedule_lines.upper_elements(self.values())
        with self.database.reading() as conn:
            return schedule_repository.controllers(conn, elements)

    def build(self, controller, base_date, horizon_days):
        controller = (controller or "").strip()
        values = self.values()
        with self.database.reading() as conn:
            sql_rows = schedule_repository.demand_rows(conn, controller, schedule_lines.upper_elements(values))
            registered = schedule_repository.registered_descriptions(conn, list({r[0] for r in sql_rows}))
            materials = list({r[0] for r in sql_rows})
            stocks = stock_repository.free_stock(conn, materials) if materials else {}
            done = schedule_repository.marks_of(conn, controller) if controller else {}
            rule = finished_repository.rule(conn)
        return schedule_lines.build(sql_rows, registered, stocks, done, base_date, horizon_days, rule,
                                    schedule_lines.element_types(values))

    def set_produced(self, line, produced, now):
        at = now.strftime("%Y-%m-%d %H:%M")
        with self.database.writing() as conn:
            schedule_repository.save_mark(conn, line, max(0, int(produced or 0)), at)
        return at

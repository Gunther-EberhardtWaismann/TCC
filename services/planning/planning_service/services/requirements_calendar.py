from ..domain import requirement_calendar
from ..repositories import finished_repository, materials_repository, requirements_repository


class RequirementsCalendar:

    def __init__(self, database):
        self.database = database

    def options(self, controllers=None):
        with self.database.reading() as conn:
            values = {column: requirements_repository.distinct_values(conn, column, controllers)
                      for column in ("storage_location", "mrp_element", "customer_name", "mrp_controller")}
        return ({"storage_locations": values["storage_location"], "mrp_elements": values["mrp_element"],
                 "customers": sorted({c.strip().upper() for c in values["customer_name"] if c})},
                values["mrp_controller"])

    def by_day(self, controller, year_month, locations, elements, customers=()):
        locations = [s for s in (locations or []) if s]
        with self.database.reading() as conn:
            rows = requirements_repository.calendar_lines(conn, controller, requirement_calendar.end_exclusive(year_month),
                                                          [e for e in (elements or []) if e],
                                                          [c for c in (customers or []) if c])
            stock = requirements_repository.stock_by_material(conn, locations)
        return requirement_calendar.running_balance(rows, stock)

    def finished_by_day(self, controller, year_month, locations, elements, customers):
        by_date = self.by_day(controller, year_month, locations, elements, customers)
        codes = {line[0] for lines in by_date.values() for line in lines}
        with self.database.reading() as conn:
            registered = {m["material"]: m.get("description") or "" for m in materials_repository.by_codes(conn, codes)}
            rule = finished_repository.rule(conn)
        return requirement_calendar.finished_only(by_date, registered, rule)

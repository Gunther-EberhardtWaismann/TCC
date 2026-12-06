from relowisa_shared.parameters import FIXED

from ..domain import demand_rules, schedule_lines
from ..repositories import bom_repository, materials_repository, requirements_repository, settings_repository


class DemandSync:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def settings(self):
        values = self.database.safe_read(lambda conn: settings_repository.values(conn, demand_rules.SETTING_KEYS), {})
        return {"year": values.get("demand_year") or "", "synced_at": values.get("demand_synced_at") or "",
                "summary": values.get("demand_summary") or ""}

    def years(self):
        elements = schedule_lines.demand_elements(self.parameters.current())
        return self.database.safe_read(lambda conn: requirements_repository.demand_years(conn, elements), [])

    def sync(self, year, now):
        values = self.parameters.current()
        words = demand_rules.family_words(values)
        with self.database.writing() as conn:
            year = str(year or settings_repository.get(conn, "demand_year") or now.year)
            demand, months_with_data = demand_rules.monthly_demand(
                requirements_repository.demand_by_month(conn, year, schedule_lines.demand_elements(values)))
            info = {m: (demand_rules.clean_text(text), controller)
                    for m, (text, controller) in requirements_repository.info_by_material(conn).items()}
            descriptions = bom_repository.descriptions(conn)
            existing = materials_repository.code_set(conn)
            created = 0
            for material in demand:
                if material in existing:
                    continue
                text, controller = info.get(material, ("", ""))
                description = descriptions.get(material) or text
                materials_repository.insert_from_demand(conn, material, description, controller,
                                                        demand_rules.guess_family(description, words))
                created += 1
            for material in materials_repository.without_description(conn):
                text = descriptions.get(material) or info.get(material, ("", ""))[0]
                if text:
                    materials_repository.set_description(conn, material, text)
            rows = [demand_rules.demand_row(demand.get(m, {}), months_with_data) + [m]
                    for m in materials_repository.codes(conn)]
            materials_repository.set_demands(conn, rows)
            settings_repository.put(conn, "demand_year", year)
            settings_repository.put(conn, "demand_synced_at", now.strftime("%Y-%m-%d %H:%M:%S"))
            settings_repository.put(conn, "demand_summary", demand_rules.summary_text(len(demand), created))
        return {"year": year, "created": created, "with_demand": len(demand), "months": sorted(months_with_data)}

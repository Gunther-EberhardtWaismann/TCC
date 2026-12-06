import hashlib
import json

from ..domain import disc_series
from ..repositories import cycle_times_repository, machines_repository, materials_repository, settings_repository

TABLES = tuple(dict.fromkeys(("machines", "materials", "material_cycle_times", "planning_settings")
                             + disc_series.SOURCE_TABLES))


class ReferenceData:

    def __init__(self, database, discs):
        self.database = database
        self.discs = discs

    def compute(self):
        with self.database.reading(rows=False) as conn:
            machines = machines_repository.reference_rows(conn)
            materials = materials_repository.reference_rows(conn)
            cycle_times = cycle_times_repository.reference_rows(conn)
            demand = {"year": str(settings_repository.get(conn, "demand_year", "") or ""),
                      "rows": materials_repository.demand_reference_rows(conn)}
        labels = self.discs.labels([row[0] for row in materials])
        materials = [row + [labels.get(row[0], "")] for row in materials]
        body = json.dumps([machines, materials, demand, cycle_times], default=str, sort_keys=True)
        return {"version": hashlib.sha1(body.encode("utf-8"), usedforsecurity=False).hexdigest(), "machines": machines,
                "materials": materials, "demand": demand, "cycle_times": cycle_times}

    def snapshot(self):
        return self.database.memo("reference.snapshot", TABLES, self.compute)

    def version(self):
        return {"version": self.snapshot()["version"]}

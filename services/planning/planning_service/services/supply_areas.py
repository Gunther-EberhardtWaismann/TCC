from relowisa_shared.parameters import FIXED

from ..domain import supply_areas
from ..repositories import supply_area_repository


class SupplyAreas:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def categories(self):
        return tuple(self.parameters.current()["sap.kanban_categories"])

    def compute(self, categories=None):
        with self.database.reading(rows=False) as conn:
            return supply_areas.build(*supply_area_repository.sources(conn), categories or self.categories())

    def data(self):
        categories = self.categories()
        return self.database.memo("supply.areas", supply_areas.SOURCE_TABLES, lambda: self.compute(categories),
                                  extra=categories)

    def shown(self):
        return int(self.parameters.current()["sap.areas_shown"])

    def areas_of(self, material):
        return self.data()["areas"].get(str(material or "").strip(), ())

    def label_of(self, material):
        areas = self.areas_of(material)
        return areas[0]["code"] if areas else ""

    def labels(self, materials):
        areas = self.data()["areas"]
        return {m: areas[m][0]["code"] for m in set(materials) if m in areas}

    def is_routed(self, material):
        return material in self.data()["routed"]

    def materials_of(self, codes):
        wanted = set(codes)
        return {m for m, items in self.data()["areas"].items() if any(a["code"] in wanted for a in items)}

    def catalog(self):
        return supply_areas.catalog(self.data())

    def storage_name(self, location):
        return self.data()["locations"].get(str(location or "").strip(), "")

    def save_cycles(self, conn, frame, allowed=None):
        rows, count = supply_areas.cycle_rows(frame, allowed)
        supply_area_repository.replace(conn, rows, allowed)
        return count

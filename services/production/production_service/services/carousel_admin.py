from relowisa_shared.parameters import FIXED
from relowisa_shared.timekeeping import clock

from ..domain import carousel_slides as slides_rules
from ..domain.errors import ProductionError
from ..repositories import carousels_repository as carousels


class CarouselAdmin:

    def __init__(self, database, catalog, parameters=FIXED):
        self.database = database
        self.catalog = catalog
        self.parameters = parameters

    def standard_seconds(self):
        return int(self.parameters.current()["tv.slide_seconds"])

    def list_page(self):
        with self.database.reading() as conn:
            rows = carousels.all_carousels(conn)
            counts = carousels.slide_counts(conn)
        for row in rows:
            row["slides"] = counts.get(row["id"], 0)
        return {"carousels": rows, "standard_seconds": self.standard_seconds()}

    def choices(self, conn):
        known = self.catalog.processes(conn)
        return {"pdcl": self.catalog.pdcls(conn, known), "process": sorted({name for name, _pdcl in known},
                                                                           key=str.casefold),
                "mae": [r["mae"] for r in self.catalog.machines(conn)]}

    def edit_page(self, carousel_id):
        with self.database.reading() as conn:
            carousel = self.required(conn, carousel_id)
            rows = carousels.slides_of(conn, carousel_id)
            choices = self.choices(conn)
        for row in rows:
            for field in slides_rules.FILTER_FIELDS:
                row[field + "_list"] = slides_rules.values_of(row[field])
        return {"carousel": carousel, "slides": rows, "choices": choices, "standard_seconds": self.standard_seconds(),
                "most_slides": slides_rules.MOST_SLIDES}

    @staticmethod
    def required(conn, carousel_id):
        found = carousels.find(conn, carousel_id)
        if found is None:
            raise ProductionError("Carousel not found.")
        return found

    @staticmethod
    def check_name(conn, name, carousel_id=None):
        other = carousels.named(conn, name)
        if other is not None and other != carousel_id:
            raise ProductionError("There is already a carousel with this name.")

    def create(self, name, zone_name):
        values = slides_rules.carousel_values(name, "", True)
        with self.database.writing() as conn:
            self.check_name(conn, values["name"])
            return carousels.add(conn, values, clock.stamp(zone_name))

    def save(self, carousel_id, name, seconds, active, zone_name):
        values = slides_rules.carousel_values(name, seconds, active)
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            self.check_name(conn, values["name"], carousel_id)
            carousels.update(conn, carousel_id, values, clock.stamp(zone_name))

    def delete(self, carousel_id):
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            carousels.delete(conn, carousel_id)

    def add_slide(self, carousel_id, values, zone_name):
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            rows = carousels.slides_of(conn, carousel_id)
            if len(rows) >= slides_rules.MOST_SLIDES:
                raise ProductionError("A carousel holds at most 40 slides.")
            slide_id = carousels.add_slide(conn, carousel_id, len(rows) + 1, values)
            carousels.touch(conn, carousel_id, clock.stamp(zone_name))
        return slide_id

    def save_slide(self, carousel_id, slide_id, values, zone_name):
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            carousels.update_slide(conn, carousel_id, slide_id, values)
            carousels.touch(conn, carousel_id, clock.stamp(zone_name))

    def delete_slide(self, carousel_id, slide_id, zone_name):
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            carousels.delete_slide(conn, carousel_id, slide_id)
            carousels.set_order(conn, carousel_id, [r["id"] for r in carousels.slides_of(conn, carousel_id)])
            carousels.touch(conn, carousel_id, clock.stamp(zone_name))

    def move_slide(self, carousel_id, slide_id, step, zone_name):
        with self.database.writing() as conn:
            self.required(conn, carousel_id)
            ids = [r["id"] for r in carousels.slides_of(conn, carousel_id)]
            carousels.set_order(conn, carousel_id, slides_rules.moved(ids, slide_id, step))
            carousels.touch(conn, carousel_id, clock.stamp(zone_name))

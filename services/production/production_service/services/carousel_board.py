from relowisa_shared.parameters import FIXED

from ..domain import carousel_slides as slides_rules
from ..domain.errors import ProductionError
from ..repositories import carousels_repository as carousels
from .indicator_pages import TV_TABLES, IndicatorQuery, base_path

CAROUSEL_TABLES = TV_TABLES + ("indicator_carousels", "indicator_carousel_slides")


class CarouselBoard:

    def __init__(self, database, pages, parameters=FIXED):
        self.database = database
        self.pages = pages
        self.parameters = parameters

    def active(self):
        with self.database.reading() as conn:
            rows = [r for r in carousels.all_carousels(conn) if r["active"]]
            counts = carousels.slide_counts(conn)
        for row in rows:
            row["slides"] = counts.get(row["id"], 0)
        return rows

    def stamp(self, today):
        return self.pages.stamp(today, CAROUSEL_TABLES)

    def load(self, carousel_id):
        with self.database.reading() as conn:
            carousel = carousels.find(conn, carousel_id)
            rows = carousels.slides_of(conn, carousel_id) if carousel else []
        if carousel is None or not carousel["active"]:
            raise ProductionError("Carousel not found or switched off.")
        return carousel, rows

    def build(self, carousel_id, today, access):
        carousel, rows = self.load(carousel_id)
        standard = int(self.parameters.current()["tv.slide_seconds"])
        built, cache = [], {}
        for slide in rows:
            wanted = IndicatorQuery(**slides_rules.query_values(slide, today))
            path = base_path(wanted.view)
            if not access.sees(path):
                continue
            key = (wanted, path)
            if key not in cache:
                cache[key] = self.pages.build(wanted, today, access.rows(path))
            built.append({"slide": slide, "data": cache[key],
                          "seconds": slides_rules.seconds_of(slide, carousel, standard)})
        return {"carousel": carousel, "slides": built, "shape": slides_rules.shape_of(carousel, rows),
                "hidden": len(rows) - len(built)}

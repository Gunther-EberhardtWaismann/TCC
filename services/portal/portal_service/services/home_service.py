COUNTERS = ("materials", "machines", "loops", "parameters", "stock", "requirements", "bom", "work_centers")


class HomeService:

    def __init__(self, planning):
        self.planning = planning

    def stats(self, session):
        try:
            found = self.planning.get_json("/internal/summary", session) or {}
        except Exception:
            found = {}
        return {name: int(found.get(name) or 0) for name in COUNTERS}

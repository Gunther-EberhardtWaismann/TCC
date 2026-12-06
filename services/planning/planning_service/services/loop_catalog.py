from ..domain import distribution
from ..repositories import loops_repository, machines_repository, materials_repository, parameters_repository


class LoopCatalog:

    def __init__(self, database, oee):
        self.database = database
        self.oee = oee

    def listing(self, scope):
        with self.database.reading() as conn:
            return loops_repository.with_counts(conn, scope)

    def api_rows(self):
        with self.database.reading() as conn:
            return loops_repository.api_rows(conn)

    def by_id(self, loop_id):
        with self.database.reading() as conn:
            return loops_repository.by_id(conn, loop_id)

    def controller_options(self):
        with self.database.reading() as conn:
            return materials_repository.controller_options(conn)

    @staticmethod
    def values(number, description, owner, family, controller_text):
        return {"number": number, "description": description, "owner": owner, "family": family,
                "mrp_controller": ",".join(distribution.controllers(controller_text))}

    def create(self, values, plant_id, stamp):
        if values["number"] < 1:
            return "Loop number must be a positive integer."
        with self.database.writing() as conn:
            if loops_repository.number_taken(conn, values["number"]):
                return f"Loop {values['number']} already exists."
            loops_repository.insert(conn, values, plant_id, stamp)
        return None

    def update(self, loop, values):
        if values["number"] < 1:
            return "Loop number must be a positive integer."
        with self.database.writing() as conn:
            if loops_repository.number_taken(conn, values["number"], loop["id"]):
                return f"Loop {values['number']} already exists."
            loops_repository.update(conn, loop["id"], values)
            if values["number"] != loop["number"]:
                materials_repository.renumber_loop(conn, loop["number"], values["number"])
        return None

    def active_machines(self, loop):
        with self.database.reading() as conn:
            return machines_repository.active_of_loop(conn, loop["number"])

    def delete(self, loop):
        with self.database.writing() as conn:
            if machines_repository.count_active_of_loop(conn, loop["number"]):
                machines_repository.deactivate_loop(conn, loop["number"])
            loops_repository.delete(conn, loop["id"])

    def materials(self, loop):
        with self.database.reading() as conn:
            return materials_repository.by_loop(conn, loop["number"])

    def machines(self, loop):
        with self.database.reading() as conn:
            return machines_repository.of_loop(conn, loop["number"])

    def api_materials(self, loop):
        with self.database.reading() as conn:
            return materials_repository.api_of_loop(conn, loop["number"])

    def api_machines(self, loop):
        with self.database.reading() as conn:
            return machines_repository.api_of_loop(conn, loop["number"])

    def api_parameters(self, loop, overlay):
        with self.database.reading() as conn:
            rows = parameters_repository.of_loop(conn, loop["number"])
        keep = ("id", "evaluation_month", "pot_days", "pot_total", "oee_without_setup", "oee_source", "max_pull",
                "max_pull_s1", "max_pull_s2", "max_pull_s3", "max_pull_total", "machine_code")
        return [{k: v for k, v in overlay(r).items() if k in keep} for r in rows]

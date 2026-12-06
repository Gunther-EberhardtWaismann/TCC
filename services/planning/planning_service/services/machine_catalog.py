from ..repositories import loops_repository, machines_repository


class MachineCatalog:

    def __init__(self, database):
        self.database = database

    def listing(self, scope):
        with self.database.reading() as conn:
            return machines_repository.listing(conn, scope)

    def by_id(self, machine_id):
        with self.database.reading() as conn:
            return machines_repository.by_id(conn, machine_id)

    def loops_for(self, view):
        with self.database.reading() as conn:
            rows = [{"number": n, "description": d} for n, d in sorted(loops_repository.number_descriptions(conn))]
        scope = view.scope
        return [r for r in rows if view.can_edit(scope.loop_family(r["number"]) if scope is not None else None,
                                                 view.loop_department(r["number"]))]

    def create(self, data, plant_id):
        if not data["code"]:
            return "Machine code is required."
        with self.database.writing() as conn:
            if machines_repository.code_taken(conn, data["code"]):
                return f"Machine {data['code']} already exists."
            machines_repository.insert(conn, data, plant_id)
        return None

    def update(self, machine_id, data):
        with self.database.writing() as conn:
            if machines_repository.code_taken(conn, data["code"], machine_id):
                return f"Machine {data['code']} already exists."
            machines_repository.update(conn, machine_id, data)
            if "department_id" in data:
                machines_repository.set_department(conn, machine_id, data["department_id"])
        return None

    def delete(self, machine_id):
        with self.database.writing() as conn:
            machines_repository.delete(conn, machine_id)

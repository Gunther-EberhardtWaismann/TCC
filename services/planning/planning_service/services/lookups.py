from ..repositories import loops_repository, machines_repository


class PlanningLookups:

    def __init__(self, database):
        self.database = database

    def calculation_choices(self, view=None):
        with self.database.reading() as conn:
            machines = [{"id": m["id"], "code": m["code"], "loop_num": m["loop_num"]}
                        for m in machines_repository.active(conn)]
            loops = [{"number": number, "description": description}
                     for number, description in sorted(loops_repository.number_descriptions(conn))]
        if view is not None and view.limited:
            machine_ids, numbers = view.machine_ids(), view.loops()
            machines = [m for m in machines if m["id"] in machine_ids]
            loops = [loop for loop in loops if loop["number"] in numbers]
        machines.sort(key=lambda m: str(m["code"] or ""))
        return machines, loops

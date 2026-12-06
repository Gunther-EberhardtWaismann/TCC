from ..repositories import org_repository


class OrgData:

    def __init__(self, database):
        self.database = database

    def planning(self):
        with self.database.reading() as conn:
            usage = org_repository.family_usage(conn)
            return {"machines": org_repository.machines(conn), "loops": org_repository.loops(conn),
                    "materials": {code: counts.get("materials", 0) for code, counts in usage.items()},
                    "usage": usage, "controllers": org_repository.controllers(conn)}

from relowisa_shared.security.policy import LEVEL_RANK
from relowisa_shared.security.policy_source import PolicySource

from ..repositories import policy_repository as repo


class PolicyService:

    def __init__(self, database):
        self.database = database
        self.source = PolicySource(self.snapshot_data)

    def snapshot_data(self):
        with self.database.reading() as conn:
            return {
                "groups": repo.groups(conn),
                "plants": repo.plants(conn),
                "plant_links": repo.plant_links(conn),
                "screens": repo.screens(conn, LEVEL_RANK),
                "filters": repo.filters(conn),
                "imports": repo.imports(conn),
                "settings": repo.settings(conn),
                "departments": repo.departments(conn),
                "families": repo.families(conn),
                "controllers": repo.controllers(conn),
            }

    def current(self):
        return self.source.current()

    def changed(self):
        self.source.invalidate()

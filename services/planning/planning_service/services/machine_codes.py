from ..repositories import machines_repository


class LocalMachineCodes:

    def __init__(self, database):
        self.database = database

    def __call__(self):
        found = self.database.safe_read(machines_repository.codes, {})
        return {int(key): str(code or "").upper() for key, code in found.items()}

from ..repositories import areas_repository


def cleaned(values):
    return sorted({str(v).strip() for v in values if v is not None and str(v).strip()})


class FieldOptions:

    def __init__(self, database):
        self.database = database

    def options(self):
        with self.database.reading() as conn:
            return {"process": cleaned(areas_repository.names(conn)), "pdcl": cleaned(areas_repository.pdcls(conn))}

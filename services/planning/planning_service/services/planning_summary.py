from ..repositories import summary_repository


class PlanningSummary:

    def __init__(self, database):
        self.database = database

    def counts(self):
        with self.database.reading(rows=False) as conn:
            return summary_repository.counts(conn)

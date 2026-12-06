from ..repositories import import_log_repository


class ImportJournal:

    def __init__(self, database, warmup=None):
        self.database = database
        self.warmup = warmup

    def record(self, kind, file_name, rows, status, message, stamp):
        try:
            with self.database.writing() as conn:
                import_log_repository.add(conn, kind, file_name, rows, status, message, stamp)
        except Exception as exc:
            print(f"Could not record the import of {kind}: {exc}")
            return
        if status == "ok" and self.warmup is not None:
            self.warmup.start()

    def latest(self):
        with self.database.reading() as conn:
            return import_log_repository.latest(conn)

    def recent(self, limit=30):
        with self.database.reading() as conn:
            return import_log_repository.recent(conn, limit)

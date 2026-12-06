from relowisa_shared.timekeeping import clock

from ..repositories import confirmations_repository, goals_repository, history_repository, import_log_repository


class ImportJournal:

    def __init__(self, database):
        self.database = database

    def record(self, kind, file_name, rows, status, message, zone_name):
        with self.database.writing() as conn:
            import_log_repository.add(conn, kind, file_name, rows, status, message, clock.stamp(zone_name))

    def last_successful(self, kind):
        with self.database.reading() as conn:
            return import_log_repository.latest(conn)[1].get(kind)

    def history_months(self):
        def read():
            with self.database.reading() as conn:
                return history_repository.month_loads(conn)
        return self.database.memo("imports.history_months", ("oee_history", "oee_history_imports"), read)

    def summary(self):
        with self.database.reading() as conn:
            last, last_ok = import_log_repository.latest(conn)
            counts = {"oee_history": history_repository.count(conn), "process_goals": goals_repository.count(conn),
                      "confirmations": confirmations_repository.count(conn)}
            recent = import_log_repository.recent(conn)
        return {"last": last, "last_ok": last_ok, "counts": counts, "recent": recent, "months": self.history_months()}

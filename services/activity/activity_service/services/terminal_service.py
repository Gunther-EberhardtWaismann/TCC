from relowisa_shared import retention
from relowisa_shared.events import LEVELS

from ..repositories import log_repository


class TerminalService:

    def __init__(self, database, policies):
        self.database = database
        self.policies = policies

    def days(self):
        return retention.log_days(self.policies.current())

    def feed(self, after=0, level="", source="", text="", limit=500):
        where, params = ["id > ?"], [int(after or 0)]
        if level in LEVELS:
            chosen = LEVELS[LEVELS.index(level):]
            where.append("level IN (%s)" % ",".join("?" * len(chosen)))
            params += list(chosen)
        if source:
            where.append("source = ?")
            params.append(source)
        if text:
            where.append("(message LIKE ? OR path LIKE ? OR computer LIKE ?)")
            params += ["%" + text + "%"] * 3
        with self.database.reading() as conn:
            rows = log_repository.lines(conn, where, params, "ASC" if after else "DESC", limit)
            total = log_repository.total(conn)
        if not after:
            rows.reverse()
        return {"rows": rows, "total": total}

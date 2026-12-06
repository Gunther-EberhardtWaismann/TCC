from .. import db
from ..parameters import for_request

ONLY_SELECT = "Only a single SELECT statement is allowed."


def checked_statement(text):
    statement = (text or "").strip().rstrip(";").strip()
    if statement and (not statement.lower().startswith(("select", "with")) or ";" in statement):
        return statement, ONLY_SELECT
    return statement, None


def transport():
    try:
        return db.tls_status()
    except Exception as exc:
        return {"error": str(exc)}


def plain_value(value):
    if value is None or isinstance(value, (int, float, str)):
        return value
    if isinstance(value, (bytes, bytearray)):
        return value.hex()
    return str(value)


class SqlConsole:

    def __init__(self, database, limit=None):
        self.database = database
        self.fixed = limit

    def row_limit(self):
        return int(self.fixed) if self.fixed else int(for_request()["lists.sql_rows"])

    def run(self, text):
        statement, error = checked_statement(text)
        limit = self.row_limit()
        result = {"columns": [], "rows": [], "truncated": False, "error": error, "limit": limit}
        if not statement or error:
            return result
        try:
            with self.database.readonly() as conn:
                cursor = conn.execute(statement)
                columns = [d[0] for d in cursor.description or []]
                fetched = cursor.fetchmany(limit + 1)
        except Exception as exc:
            result["error"] = str(exc)
            return result
        result.update(columns=columns, truncated=len(fetched) > limit,
                      rows=[[plain_value(v) for v in row] for row in fetched[:limit]])
        return result

    def tables(self):
        with self.database.readonly() as conn:
            names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' "
                                                "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
            return [[name, conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]] for name in names]

    def overview(self):
        return {"name": self.database.describe(), "size": self.database.size(), "tables": self.tables(),
                "tls": transport()}

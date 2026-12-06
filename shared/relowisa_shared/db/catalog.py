import re
import sqlite3

PRAGMA_RE = re.compile(r"^\s*PRAGMA\s+(\w+)\s*(?:\(\s*['\"]?([\w]+)['\"]?\s*\)|=\s*(\S+))?\s*;?\s*$", re.I)


def answer_locally(conn, sql, params):
    head = sql.lstrip()[:12].upper()
    if head.startswith("PRAGMA"):
        m = PRAGMA_RE.match(sql)
        if not m:
            return (None, [], 0, None)
        name, arg = m.group(1).lower(), m.group(2)
        if name == "table_info" and arg:
            return table_info(conn, arg)
        if name == "index_list" and arg:
            return index_list(conn, arg)
        if name == "index_info" and arg:
            return index_info(conn, arg)
        if name == "database_list":
            return ((("seq",), ("name",), ("file",)), [(0, "main", conn.path)], -1, None)
        return (None, [], 0, None)
    if head.startswith(("BEGIN", "START TRANSA")):
        conn.commit()
        return (None, [], 0, None)
    if re.match(r"^\s*(COMMIT|END)(\s+TRANSACTION)?\s*;?\s*$", sql, re.I):
        conn.commit()
        return (None, [], 0, None)
    if re.match(r"^\s*ROLLBACK(\s+TRANSACTION)?\s*;?\s*$", sql, re.I):
        conn.rollback()
        return (None, [], 0, None)
    if head.startswith(("VACUUM", "ANALYZE")):
        return (None, [], 0, None)
    m = re.match(r"^\s*DROP\s+INDEX\s+(IF\s+EXISTS\s+)?\"?(\w+)\"?\s*;?\s*$", sql, re.I)
    if m:
        found = conn.run_raw("SELECT DISTINCT table_name FROM information_schema.statistics WHERE table_schema = DATABASE() "
                          "AND index_name = %s", (m.group(2),))[1]
        if not found:
            if m.group(1):
                return (None, [], 0, None)
            raise sqlite3.OperationalError("no such index: " + m.group(2))
        conn.run_raw('DROP INDEX "%s" ON "%s"' % (m.group(2), found[0][0]), ())
        return (None, [], 0, None)
    return None


def columns(*names):
    return tuple((n,) for n in names)


def table_info(conn, table):
    rows = conn.run_raw(
        "SELECT c.ordinal_position - 1, c.column_name, UPPER(c.data_type), c.is_nullable = 'NO', c.column_default, "
        "COALESCE(k.seq, 0) FROM information_schema.columns c LEFT JOIN (SELECT column_name, seq_in_index AS seq "
        "FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = %s "
        "AND index_name = 'PRIMARY') k ON k.column_name = c.column_name WHERE c.table_schema = DATABASE() "
        "AND c.table_name = %s ORDER BY c.ordinal_position", (table, table))[1]
    out = []
    for cid, name, typ, notnull, default, pk in rows:
        out.append((cid, name, sqlite_type(typ), int(notnull), sqlite_default(default), int(pk)))
    return (columns("cid", "name", "type", "notnull", "dflt_value", "pk"), out, -1, None)


def sqlite_type(typ):
    typ = (typ or "").upper()
    if typ in ("BIGINT", "INT", "INTEGER", "SMALLINT", "MEDIUMINT"):
        return "INTEGER"
    if typ == "TINYINT":
        return "BOOLEAN"
    if typ in ("DOUBLE", "FLOAT", "DECIMAL"):
        return "REAL"
    if "BLOB" in typ or "BINARY" in typ:
        return "BLOB"
    return "TEXT"


def sqlite_default(default):
    if default is None:
        return None
    text = str(default)
    if "now()" in text.lower() or "current_timestamp" in text.lower():
        return "datetime('now','localtime')"
    if re.fullmatch(r"-?\d+(\.\d+)?", text):
        return text
    if text.startswith("_utf8mb4\\'") or text.startswith("_utf8mb4'"):
        text = text.split("'", 1)[1].rstrip("\\'").rstrip("'")
    return "'%s'" % text.strip("'").replace("'", "''")


def index_list(conn, table):
    rows = conn.run_raw(
        "SELECT index_name, MIN(non_unique) FROM information_schema.statistics WHERE table_schema = DATABASE() "
        "AND table_name = %s GROUP BY index_name ORDER BY index_name", (table,))[1]
    out = [(i, name, 0 if nu else 1, "pk" if name == "PRIMARY" else "c", 0) for i, (name, nu) in enumerate(rows)]
    return (columns("seq", "name", "unique", "origin", "partial"), out, -1, None)


def index_info(conn, index):
    rows = conn.run_raw(
        "SELECT seq_in_index - 1, column_name FROM information_schema.statistics WHERE table_schema = DATABASE() "
        "AND index_name = %s ORDER BY seq_in_index", (index,))[1]
    return (columns("seqno", "cid", "name"), [(s, None, c) for s, c in rows], -1, None)

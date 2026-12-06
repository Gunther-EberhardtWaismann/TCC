import re

import pymysql

from .sql_lexer import split_top


def recover(conn, text, params, exc):
    if not isinstance(exc, pymysql.err.MySQLError) or not exc.args:
        return None
    code = exc.args[0]
    head = text.lstrip().upper()
    if code == 1061 and head.startswith(("CREATE INDEX", "CREATE UNIQUE INDEX")):
        return (None, [], 0, None)
    if code == 1091 and head.startswith(("DROP INDEX", "ALTER TABLE")) and "DROP" in head:
        return (None, [], 0, None)
    if code == 1170 and head.startswith(("CREATE INDEX", "CREATE UNIQUE INDEX")):
        return conn.run_raw(index_with_prefix(conn, text), ())
    if code in (3753, 3754, 3756, 3757, 3758, 3761, 1071) and head.startswith(("CREATE INDEX", "CREATE UNIQUE INDEX")):
        return (None, [], 0, None)
    return None


INDEX_RE = re.compile(r'^\s*CREATE\s+(UNIQUE\s+)?INDEX\s+("?[\w]+"?)\s+ON\s+("?[\w]+"?)\s*\((.*)\)\s*$', re.I | re.S)


def index_with_prefix(conn, text):
    m = INDEX_RE.match(text)
    if not m:
        return text
    unique, name, table, cols = m.groups()
    table_name = table.strip('"')
    types = {r[0]: r[1] for r in conn.run_raw(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = DATABASE() "
        "AND table_name = %s", (table_name,))[1]}
    parts = []
    for col in split_top(cols):
        bare = col.strip().split()[0].strip('"')
        if types.get(bare, "").lower() in ("text", "mediumtext", "longtext", "blob", "mediumblob", "longblob"):
            parts.append('"%s"(191)' % bare + col.strip()[len(col.strip().split()[0]):])
        else:
            parts.append(col.strip())
    return "CREATE %sINDEX %s ON %s (%s)" % (unique or "", name, table, ", ".join(parts))

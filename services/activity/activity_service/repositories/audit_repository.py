def add_entry(conn, at, method, path, status):
    conn.execute("INSERT INTO audit_log (at, method, path, status) VALUES (?, ?, ?, ?)",
                 (at, method, path[:300], int(status)))


def purge_before(conn, limit):
    return conn.execute("DELETE FROM audit_log WHERE at < ?", (limit,)).rowcount


def entries(conn, text, limit=500):
    sql, args = "SELECT id, at, method, path, status FROM audit_log", []
    if text:
        sql += " WHERE path LIKE ?"
        args.append(f"%{text}%")
    return [dict(r) for r in conn.execute(sql + " ORDER BY id DESC LIMIT ?", args + [limit])]


def total(conn):
    return conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]


def export_entries(conn):
    return [list(r) for r in conn.execute("SELECT at, method, path, status FROM audit_log ORDER BY id")]


def recent_changes(conn, limit):
    return [dict(r) for r in conn.execute("SELECT at, method, path, status FROM audit_log "
                                          "WHERE method != 'GET' ORDER BY id DESC LIMIT ?", (limit,))]

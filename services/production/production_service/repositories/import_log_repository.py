def add(conn, kind, file_name, rows, status, message, now):
    conn.execute("INSERT INTO production_import_log (kind, file_name, rows, status, message, created_at) "
                 "VALUES (?, ?, ?, ?, ?, ?)",
                 (kind, file_name or "", int(rows or 0), status, (message or "")[:500], now))


def latest(conn):
    last, last_ok = {}, {}
    for r in conn.execute("SELECT * FROM production_import_log ORDER BY id"):
        last[r["kind"]] = dict(r)
        if r["status"] == "ok":
            last_ok[r["kind"]] = dict(r)
    return last, last_ok


def recent(conn, limit=30):
    return [dict(r) for r in conn.execute("SELECT * FROM production_import_log ORDER BY id DESC LIMIT ?", (limit,))]

COLUMNS = ("at", "level", "source", "computer", "method", "path", "status", "ms", "message")


def add_lines(conn, rows):
    if rows:
        conn.executemany("INSERT INTO app_log (at, level, source, computer, method, path, status, ms, message) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)


def purge_before(conn, limit):
    return conn.execute("DELETE FROM app_log WHERE at < ?", (limit,)).rowcount


def lines(conn, where, params, order, limit):
    return [dict(r) for r in conn.execute(
        f"SELECT id, at, level, source, computer, method, path, status, ms, message FROM app_log "
        f"WHERE {' AND '.join(where)} ORDER BY id {order} LIMIT ?", params + [int(limit)])]


def total(conn):
    return conn.execute("SELECT COUNT(*) FROM app_log").fetchone()[0]

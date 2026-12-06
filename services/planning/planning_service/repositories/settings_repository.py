def get(conn, key, default=None):
    row = conn.execute("SELECT value FROM planning_settings WHERE key = ?", (key,)).fetchone()
    return row[0] if row and row[0] not in (None, "") else default


def put(conn, key, value):
    conn.execute("INSERT OR REPLACE INTO planning_settings (key, value) VALUES (?, ?)", (key, str(value)))


def values(conn, keys):
    marks = ",".join("?" * len(keys))
    return {r[0]: r[1] for r in conn.execute(f"SELECT key, value FROM planning_settings WHERE key IN ({marks})",
                                             list(keys))}

PREFIX = "admin."


def save(conn, key, value):
    conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (PREFIX + key, value))


def remove(conn, key):
    conn.execute("DELETE FROM app_settings WHERE key = ?", (PREFIX + key,))

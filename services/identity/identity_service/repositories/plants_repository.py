def count_active(conn):
    return conn.execute("SELECT COUNT(*) FROM plants WHERE active = 1").fetchone()[0]


def count_all(conn):
    return conn.execute("SELECT COUNT(*) FROM plants").fetchone()[0]


def all_rows(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM plants ORDER BY code")]


def times(conn):
    return [dict(r) for r in conn.execute("SELECT id, code, name, active, timezone FROM plants ORDER BY code")]


def code_taken(conn, code, other_than=None):
    if other_than is None:
        return conn.execute("SELECT 1 FROM plants WHERE code = ?", (code,)).fetchone() is not None
    return conn.execute("SELECT 1 FROM plants WHERE code = ? AND id != ?", (code, other_than)).fetchone() is not None


def add(conn, code, name):
    conn.execute("INSERT INTO plants (code, name) VALUES (?, ?)", (code, name))


def save(conn, plant_id, code, name, active):
    conn.execute("UPDATE plants SET code = COALESCE(NULLIF(?, ''), code), name = ?, active = ? WHERE id = ?",
                 (code, name, active, plant_id))


def delete(conn, plant_id):
    conn.execute("DELETE FROM plant_links WHERE plant_id = ?", (plant_id,))
    conn.execute("DELETE FROM plants WHERE id = ?", (plant_id,))


def ids(conn):
    return [r[0] for r in conn.execute("SELECT id FROM plants").fetchall()]


def set_timezone(conn, plant_id, zone):
    conn.execute("UPDATE plants SET timezone = ? WHERE id = ?", (zone, plant_id))

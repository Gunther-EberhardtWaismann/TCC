SLIDE_VALUES = ("kind", "title", "area", "period", "pdcl", "process", "mae", "seconds")


def all_carousels(conn):
    return [dict(r) for r in conn.execute("SELECT id, name, slide_seconds, active, updated_at FROM indicator_carousels "
                                          "ORDER BY name, id")]


def find(conn, carousel_id):
    row = conn.execute("SELECT id, name, slide_seconds, active, updated_at FROM indicator_carousels WHERE id = ?",
                       (carousel_id,)).fetchone()
    return dict(row) if row else None


def named(conn, name):
    row = conn.execute("SELECT id FROM indicator_carousels WHERE LOWER(name) = LOWER(?)", (name,)).fetchone()
    return row[0] if row else None


def add(conn, values, now):
    return conn.execute("INSERT INTO indicator_carousels (name, slide_seconds, active, updated_at) VALUES (?, ?, ?, ?)",
                        (values["name"], values["slide_seconds"], values["active"], now)).lastrowid


def update(conn, carousel_id, values, now):
    conn.execute("UPDATE indicator_carousels SET name = ?, slide_seconds = ?, active = ?, updated_at = ? WHERE id = ?",
                 (values["name"], values["slide_seconds"], values["active"], now, carousel_id))


def touch(conn, carousel_id, now):
    conn.execute("UPDATE indicator_carousels SET updated_at = ? WHERE id = ?", (now, carousel_id))


def delete(conn, carousel_id):
    conn.execute("DELETE FROM indicator_carousel_slides WHERE carousel_id = ?", (carousel_id,))
    conn.execute("DELETE FROM indicator_carousels WHERE id = ?", (carousel_id,))


def slides_of(conn, carousel_id):
    return [dict(r) for r in conn.execute("SELECT id, carousel_id, seq, kind, title, area, period, pdcl, process, mae, "
                                          "seconds FROM indicator_carousel_slides WHERE carousel_id = ? "
                                          "ORDER BY seq, id", (carousel_id,))]


def slide_counts(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT carousel_id, COUNT(*) FROM indicator_carousel_slides "
                                             "GROUP BY carousel_id")}


def add_slide(conn, carousel_id, seq, values):
    return conn.execute("INSERT INTO indicator_carousel_slides (carousel_id, seq, kind, title, area, period, pdcl, "
                        "process, mae, seconds) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (carousel_id, seq) + tuple(values[k] for k in SLIDE_VALUES)).lastrowid


def update_slide(conn, carousel_id, slide_id, values):
    conn.execute("UPDATE indicator_carousel_slides SET kind = ?, title = ?, area = ?, period = ?, pdcl = ?, "
                 "process = ?, mae = ?, seconds = ? WHERE id = ? AND carousel_id = ?",
                 tuple(values[k] for k in SLIDE_VALUES) + (slide_id, carousel_id))


def delete_slide(conn, carousel_id, slide_id):
    conn.execute("DELETE FROM indicator_carousel_slides WHERE id = ? AND carousel_id = ?", (slide_id, carousel_id))


def set_order(conn, carousel_id, ids):
    conn.executemany("UPDATE indicator_carousel_slides SET seq = ? WHERE id = ? AND carousel_id = ?",
                     [(seq, slide_id, carousel_id) for seq, slide_id in enumerate(ids, 1)])

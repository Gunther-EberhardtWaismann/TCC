def families(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM needs_families ORDER BY sort_order, id")]


def group_links(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT family_id, group_id FROM needs_family_groups")]


def names(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT id, name FROM needs_families")]


def page_keys(conn):
    return {r[0] for r in conn.execute("SELECT page_key FROM needs_families")}


def next_order(conn):
    return conn.execute("SELECT COALESCE(MAX(sort_order), 0) FROM needs_families").fetchone()[0] + 10


def kind_of(conn, family_id):
    row = conn.execute("SELECT builtin, layout FROM needs_families WHERE id = ?", (family_id,)).fetchone()
    return (bool(row[0]), row[1]) if row else None


def insert(conn, key, values, order, active):
    name, layout, family, series, area, scope = values
    return conn.execute("INSERT INTO needs_families (page_key, name, layout, material_family, disc_series, supply_area, "
                        "area_scope, sort_order, builtin, active) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)",
                        (key, name, layout, family, series, area, scope, order, active)).lastrowid


def update(conn, family_id, values, order, active):
    name, layout, family, series, area, scope = values
    conn.execute("UPDATE needs_families SET name = ?, layout = ?, material_family = ?, disc_series = ?, supply_area = ?, "
                 "area_scope = ?, sort_order = ?, active = ? WHERE id = ?",
                 (name, layout, family, series, area, scope, order, active, family_id))


def delete(conn, family_id):
    conn.execute("DELETE FROM needs_families WHERE id = ?", (family_id,))
    conn.execute("DELETE FROM needs_family_groups WHERE family_id = ?", (family_id,))


def replace_groups(conn, family_id, group_ids):
    conn.execute("DELETE FROM needs_family_groups WHERE family_id = ?", (family_id,))
    conn.executemany("INSERT INTO needs_family_groups (family_id, group_id) VALUES (?, ?)",
                     [(family_id, group_id) for group_id in group_ids])


def forget_group(conn, group_id):
    conn.execute("DELETE FROM needs_family_groups WHERE group_id = ?", (group_id,))

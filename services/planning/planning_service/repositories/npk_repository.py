def rules(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM npk_rules ORDER BY family, nominal_size, subcategory")]


def any_rule(conn):
    return conn.execute("SELECT 1 FROM npk_rules LIMIT 1").fetchone() is not None


def materials(conn):
    return [dict(r) for r in conn.execute(
        "SELECT m.id, m.material, m.description, m.family, m.pieces_per_cart, m.lot_size, "
        "COALESCE(m.npk_manual, 0) AS npk_manual, n.nominal_size FROM materials m "
        "LEFT JOIN material_nominal_size n ON n.material = m.material")]


def apply_changes(conn, found):
    conn.executemany("UPDATE materials SET pieces_per_cart = ?, lot_size = ? WHERE id = ?", found)


def save_rule(conn, family, size, subcategory, npk, lot_size, stamp):
    conn.execute("INSERT INTO npk_rules (family, nominal_size, subcategory, npk, lot_size, updated_at) "
                 "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (family, nominal_size, subcategory) DO UPDATE SET "
                 "npk = excluded.npk, lot_size = excluded.lot_size, updated_at = excluded.updated_at",
                 (family, int(size or 0), subcategory or "", int(npk), int(lot_size), stamp))


def delete_rule(conn, rule_id, family):
    conn.execute("DELETE FROM npk_rules WHERE id = ? AND family = ?", (rule_id, family))


def machine_tags(conn):
    tags = {}
    for machine_id, sub in conn.execute("SELECT machine_id, subcategory FROM machine_subcategories"):
        tags.setdefault(machine_id, set()).add(sub)
    return tags


def set_machine_tags(conn, machine_id, tags):
    conn.execute("DELETE FROM machine_subcategories WHERE machine_id = ?", (machine_id,))
    conn.executemany("INSERT INTO machine_subcategories (machine_id, subcategory) VALUES (?, ?)",
                     [(machine_id, t) for t in tags])

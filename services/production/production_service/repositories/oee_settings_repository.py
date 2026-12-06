def layout_of(conn, machine_id):
    rows = conn.execute("SELECT shift, seq, label, minutes FROM oee_slot_templates WHERE machine_id = ? "
                        "ORDER BY shift, seq", (machine_id,)).fetchall()
    result = {}
    for r in rows:
        result.setdefault(r["shift"], []).append((r["seq"], r["label"], r["minutes"]))
    return result


def layout(conn, machine_id):
    for owner in (machine_id, 0):
        found = layout_of(conn, owner)
        if found:
            return found
    return {}


def has_own_layout(conn, machine_id):
    return bool(conn.execute("SELECT 1 FROM oee_slot_templates WHERE machine_id = ?", (machine_id,)).fetchone())


def replace_layout(conn, machine_id, slots):
    conn.execute("DELETE FROM oee_slot_templates WHERE machine_id = ?", (machine_id,))
    conn.executemany("INSERT INTO oee_slot_templates (machine_id, shift, seq, label, minutes) VALUES (?, ?, ?, ?, ?)",
                     [(machine_id, shift, i + 1, label, minutes)
                      for shift, parsed in slots.items() for i, (label, minutes) in enumerate(parsed)])


def reset_layout(conn, machine_id):
    conn.execute("DELETE FROM oee_slot_templates WHERE machine_id = ?", (machine_id,))


def active_reasons(conn):
    return [(r["category"], r["name"]) for r in conn.execute(
        "SELECT category, name FROM oee_reasons WHERE active = 1 ORDER BY category, name")]


def all_reasons(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM oee_reasons ORDER BY category, name")]


def add_reason(conn, category, name):
    conn.execute("INSERT OR IGNORE INTO oee_reasons (category, name) VALUES (?, ?)", (category, name))


def toggle_reason(conn, reason_id):
    conn.execute("UPDATE oee_reasons SET active = 1 - active WHERE id = ?", (reason_id,))


def delete_reason(conn, reason_id):
    conn.execute("DELETE FROM oee_reasons WHERE id = ?", (reason_id,))

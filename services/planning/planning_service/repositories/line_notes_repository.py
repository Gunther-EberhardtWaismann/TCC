from .batches import chunks, marks

COLUMNS = "id, material, need_date, line_type, controller, reason, body, created_at, updated_at"


def of_line(conn, material, day):
    return [dict(r) for r in conn.execute(
        f"SELECT {COLUMNS} FROM schedule_notes WHERE material = ? AND need_date = ? ORDER BY created_at, id",
        (material, day))]


def of_lines(conn, pairs):
    wanted = set(pairs)
    found = []
    for block in chunks(sorted({material for material, _day in wanted})):
        found += [dict(r) for r in conn.execute(
            f"SELECT {COLUMNS} FROM schedule_notes WHERE material IN ({marks(block)}) "
            f"ORDER BY material, need_date, created_at, id", block) if (r["material"], r["need_date"]) in wanted]
    return found


def by_id(conn, note_id):
    row = conn.execute(f"SELECT {COLUMNS} FROM schedule_notes WHERE id = ?", (note_id,)).fetchone()
    return dict(row) if row else None


def counts(conn, materials):
    found = {}
    for block in chunks(sorted(set(materials))):
        for material, day, total in conn.execute(
                f"SELECT material, need_date, COUNT(*) FROM schedule_notes WHERE material IN ({marks(block)}) "
                f"GROUP BY material, need_date", block):
            found[(material, day)] = int(total)
    return found


def add(conn, line, reason, body, at):
    return conn.execute(
        "INSERT INTO schedule_notes (material, need_date, line_type, controller, reason, body, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (line["material"], line["date"], line["type"], line["controller"], reason, body, at)).lastrowid


def change(conn, note_id, reason, body, at):
    conn.execute("UPDATE schedule_notes SET reason = ?, body = ?, updated_at = ? WHERE id = ?",
                 (reason, body, at, note_id))


def delete(conn, note_id):
    conn.execute("DELETE FROM schedule_notes WHERE id = ?", (note_id,))


def count_of(conn, material, day):
    return int(conn.execute("SELECT COUNT(*) FROM schedule_notes WHERE material = ? AND need_date = ?",
                            (material, day)).fetchone()[0])

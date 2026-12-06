from .batches import marks

COLUMNS = "id, box_id, body, created_at, updated_at"


def of_box(conn, box_id):
    return [dict(r) for r in conn.execute(
        f"SELECT {COLUMNS} FROM production_box_notes WHERE box_id = ? ORDER BY created_at, id", (box_id,))]


def counts(conn, box_ids):
    if not box_ids:
        return {}
    return {box_id: int(total) for box_id, total in conn.execute(
        f"SELECT box_id, COUNT(*) FROM production_box_notes WHERE box_id IN ({marks(box_ids)}) GROUP BY box_id",
        list(box_ids))}


def add(conn, box_id, body, at):
    return conn.execute("INSERT INTO production_box_notes (box_id, body, created_at) VALUES (?, ?, ?)",
                        (box_id, body, at)).lastrowid

from ..domain.box_states import CANCELLED, OPEN, RECEIVED
from .batches import marks

BOX_COLUMNS = "id, serial, controller, material, description, quantity, status, created_at, received_at, cancelled_at"


def boxed(conn, controller):
    return {"%s|%s|%s" % (material, day, kind): int(total) for material, day, kind, total in conn.execute(
        "SELECT i.material, i.need_date, i.line_type, SUM(i.quantity) FROM production_box_items i "
        "JOIN production_boxes b ON b.id = i.box_id WHERE b.controller = ? AND b.status != ? "
        "GROUP BY i.material, i.need_date, i.line_type", (controller, CANCELLED))}


def add_box(conn, values):
    return conn.execute(
        "INSERT INTO production_boxes (serial, controller, material, description, quantity, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (values["serial"], values["controller"], values["material"], values["description"], values["quantity"], OPEN,
         values["at"])).lastrowid


def add_items(conn, box_id, lines):
    conn.executemany("INSERT INTO production_box_items (box_id, material, description, need_date, line_type, "
                     "quantity) VALUES (?, ?, ?, ?, ?, ?)",
                     [(box_id, line["material"], line.get("description") or "", line["date"], line["type"],
                       line["quantity"]) for line in lines])


def by_id(conn, box_id):
    row = conn.execute(f"SELECT {BOX_COLUMNS} FROM production_boxes WHERE id = ?", (box_id,)).fetchone()
    return dict(row) if row else None


def by_ids(conn, ids):
    if not ids:
        return []
    return [dict(r) for r in conn.execute(
        f"SELECT {BOX_COLUMNS} FROM production_boxes WHERE id IN ({marks(ids)})", list(ids))]


def listing(conn, controller, status, limit, among=None):
    if among is not None and not among:
        return []
    where, args = [], []
    if controller:
        where.append("controller = ?")
        args.append(controller)
    if among:
        where.append(f"controller IN ({marks(among)})")
        args.extend(among)
    if status != "all":
        where.append("status = ?")
        args.append(status)
    sql = f"SELECT {BOX_COLUMNS} FROM production_boxes"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT %d" % int(limit)
    return [dict(r) for r in conn.execute(sql, args)]


def lines_of(conn, box_ids):
    found = {}
    if not box_ids:
        return found
    for box_id, material, description, day, kind, quantity in conn.execute(
            f"SELECT box_id, material, description, need_date, line_type, quantity FROM production_box_items "
            f"WHERE box_id IN ({marks(box_ids)}) ORDER BY material, need_date, line_type", list(box_ids)):
        found.setdefault(box_id, []).append({"material": material, "description": description or "", "date": day,
                                             "type": kind, "quantity": int(quantity)})
    return found


def controllers(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT controller FROM production_boxes ORDER BY controller")]


def cancel(conn, box_id, at):
    return conn.execute("UPDATE production_boxes SET status = ?, cancelled_at = ? WHERE id = ? AND status = ?",
                        (CANCELLED, at, box_id, OPEN)).rowcount


def receive(conn, box_id, at):
    return conn.execute("UPDATE production_boxes SET status = ?, received_at = ? WHERE id = ? AND status = ?",
                        (RECEIVED, at, box_id, OPEN)).rowcount


def undo_receipt(conn, box_id):
    return conn.execute("UPDATE production_boxes SET status = ?, received_at = NULL WHERE id = ? AND status = ?",
                        (OPEN, box_id, RECEIVED)).rowcount


def counts(conn, controller, among=None):
    if among is not None and not among:
        return {}
    if controller:
        where, args = "WHERE controller = ? ", (controller,)
    elif among:
        where, args = f"WHERE controller IN ({marks(among)}) ", tuple(among)
    else:
        where, args = "", ()
    return {status: int(total) for status, total in conn.execute(
        f"SELECT status, COUNT(*) FROM production_boxes {where}GROUP BY status", args)}

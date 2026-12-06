import sqlite3

from .batches import chunks, marks


def controllers(conn, elements):
    if not elements:
        return []
    return [r[0] for r in conn.execute(
        f"SELECT DISTINCT mrp_controller FROM requirements WHERE mrp_controller IS NOT NULL AND mrp_controller != '' "
        f"AND UPPER(mrp_element) IN ({marks(elements)}) AND mrp_date IS NOT NULL AND mrp_date != '' "
        f"AND quantity > 0 ORDER BY mrp_controller", list(elements))]


def demand_rows(conn, controller, elements):
    if not elements:
        return []
    return [tuple(r) for r in conn.execute(f"""
        SELECT material, SUBSTR(mrp_date, 1, 10) AS day, mrp_element, SUM(quantity) AS qty,
               GROUP_CONCAT(DISTINCT NULLIF(customer_name, '')) AS customers, MAX(short_text) AS description
        FROM requirements
        WHERE UPPER(mrp_controller) = ? AND UPPER(mrp_element) IN ({marks(elements)})
          AND mrp_date IS NOT NULL AND mrp_date != '' AND quantity > 0
        GROUP BY material, SUBSTR(mrp_date, 1, 10), mrp_element
    """, [controller.upper()] + list(elements))]


def registered_descriptions(conn, materials):
    registered = {}
    try:
        for block in chunks(materials):
            for material, description in conn.execute(
                    f"SELECT material, description FROM materials WHERE material IN ({marks(block)})", block):
                registered[material] = description or ""
    except sqlite3.OperationalError:
        return registered
    return registered


def marks_of(conn, controller):
    return {(m, d, t): {"at": at or "", "quantity": q}
            for m, d, t, q, at in conn.execute(
                "SELECT material, need_date, type, quantity, done_at FROM schedule_done WHERE controller = ?",
                (controller,))}


def save_mark(conn, line, quantity, at):
    controller, material, need_date, kind = line
    if (quantity or 0) > 0:
        conn.execute("INSERT OR REPLACE INTO schedule_done (controller, material, need_date, type, quantity, done_at) "
                     "VALUES (?, ?, ?, ?, ?, ?)", (controller, material, need_date, kind, quantity, at))
    else:
        conn.execute("DELETE FROM schedule_done WHERE controller = ? AND material = ? AND need_date = ? AND type = ?",
                     (controller, material, need_date, kind))

import sqlite3

from relowisa_shared.security.departments import NEVER, marks, text_of

EXCLUDED = "UPPER(COALESCE(m.description, '') || ' ' || COALESCE(r.short_text, '')) NOT LIKE ?"
DESCRIPTION_SOURCES = ("SELECT material, description FROM materials",
                       "SELECT material, description FROM material_descriptions",
                       "SELECT material, MAX(short_text) FROM requirements GROUP BY material")


def exclusion(texts):
    words = [text for text in texts if text]
    return "".join(f" AND {EXCLUDED}" for _ in words), [f"%{text}%" for text in words]


def demand_rows(conn, texts):
    clauses, args = exclusion(texts)
    rows = conn.execute(
        "SELECT r.material, r.mrp_element, COALESCE(r.customer_name, ''), substr(r.mrp_date, 1, 10), SUM(r.quantity), "
        "MAX(r.mrp_controller), MAX(COALESCE(m.description, r.short_text)) "
        f"FROM requirements r LEFT JOIN materials m ON m.material = r.material WHERE r.mrp_date <> ''{clauses} "
        "GROUP BY r.material, r.mrp_element, COALESCE(r.customer_name, ''), substr(r.mrp_date, 1, 10)", args)
    return [(r[0], r[1], r[2], r[3] or "", float(r[4] or 0), r[5] or "", r[6] or "") for r in rows]


def elements_by_use(conn):
    return [r[0] for r in conn.execute(
        "SELECT mrp_element FROM requirements WHERE mrp_element <> '' GROUP BY mrp_element ORDER BY COUNT(*) DESC")]


def customers(conn, controllers=None):
    if controllers is None:
        return [r[0] for r in conn.execute(
            "SELECT DISTINCT customer_name FROM requirements WHERE customer_name <> '' ORDER BY customer_name")]
    wanted = sorted(controllers) or [NEVER]
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT customer_name FROM requirements WHERE customer_name <> '' AND "
        f"{text_of('mrp_controller')} IN ({marks(wanted)}) ORDER BY customer_name", wanted)]


def years(conn):
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT substr(mrp_date, 1, 4) AS y FROM requirements WHERE mrp_date <> '' ORDER BY y")
        if str(r[0] or "").isdigit()]


def stock_rows(conn):
    return [tuple(r) for r in conn.execute(
        "SELECT material, storage_location, storage_type, storage_bin, stock_category, total_qty FROM warehouse_stock")]


def description_sources(conn):
    found = []
    for sql in DESCRIPTION_SOURCES:
        try:
            found.append([(r[0], r[1]) for r in conn.execute(sql)])
        except sqlite3.Error:
            found.append([])
    return found


def tn_by_material(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT material, tn FROM materials")}


def requirement_materials(conn):
    return frozenset(r[0] for r in conn.execute("SELECT DISTINCT material FROM requirements"))


def loops_with_materials(conn):
    return sorted({int(r[0]) for r in conn.execute("SELECT DISTINCT loop_num FROM materials WHERE loop_num > 0")})


def material_controllers(conn):
    return {r[0]: (r[1], r[2]) for r in conn.execute("SELECT material, description, mrp_controller FROM materials")}


import sqlite3

from relowisa_shared.security.departments import NEVER, text_of

from ..domain.stock_rules import FREE
from .batches import chunks, marks
from .filters import filters_sql

REQUIREMENT_COLUMNS = ("customer_name", "material", "short_text", "mrp_element_data", "mrp_element",
                       "net_value", "quantity", "stock", "mrp_date", "req_av_date",
                       "req_delivery_date", "mrp_controller")
COLUMNS = REQUIREMENT_COLUMNS


def dated_demands(conn, materials, elements):
    elements = [e for e in (elements or ()) if e]
    demands = {}
    if not materials or not elements:
        return demands
    for block in chunks(materials):
        sql = f"""
            SELECT material, mrp_date, SUM(COALESCE(quantity, 0)) AS qty,
                   GROUP_CONCAT(DISTINCT NULLIF(customer_name, '')) AS customers
            FROM requirements
            WHERE material IN ({marks(block)})
              AND mrp_element COLLATE NOCASE IN ({marks(elements)})
              AND mrp_date IS NOT NULL AND mrp_date != ''
              AND COALESCE(quantity, 0) > 0
            GROUP BY material, mrp_date
            ORDER BY material, mrp_date
        """
        for material, day, qty, customers in conn.execute(sql, list(block) + elements):
            demands.setdefault(material, []).append((day, float(qty or 0), customers or ""))
    return demands


def count(conn, filters=None):
    clauses, params = filters_sql(filters, REQUIREMENT_COLUMNS)
    return conn.execute(f"SELECT COUNT(*) FROM requirements WHERE 1=1{clauses}", params).fetchone()[0]


def page(conn, limit, offset, filters=None, order_by=None, order_dir="ASC"):
    clauses, params = filters_sql(filters, REQUIREMENT_COLUMNS)
    order_by = order_by if order_by in REQUIREMENT_COLUMNS else "material"
    order_dir = "DESC" if str(order_dir).upper() == "DESC" else "ASC"
    return [dict(r) for r in conn.execute(
        f"SELECT * FROM requirements WHERE 1=1{clauses} ORDER BY {order_by} {order_dir} LIMIT ? OFFSET ?",
        params + [limit, offset])]


def distinct_values(conn, column, controllers=None):
    if column not in REQUIREMENT_COLUMNS:
        return []
    where, args = "", []
    if controllers is not None:
        args = sorted(controllers) or [NEVER]
        where = f" AND {text_of('mrp_controller')} IN ({marks(args)})"
    try:
        return [r[0] for r in conn.execute(
            f"SELECT DISTINCT {column} FROM requirements WHERE {column} IS NOT NULL AND {column} != ''{where} "
            f"ORDER BY {column}", args)]
    except sqlite3.Error:
        return []


def stock_by_material(conn, storage_locations):
    if storage_locations:
        rows = conn.execute(f"SELECT material, SUM(COALESCE(available_qty, 0)) FROM warehouse_stock "
                            f"WHERE storage_location IN ({marks(storage_locations)}) AND {FREE} GROUP BY material",
                            storage_locations)
    else:
        rows = conn.execute(f"SELECT material, SUM(COALESCE(available_qty, 0)) FROM warehouse_stock WHERE {FREE} "
                            f"GROUP BY material")
    return {material: float(qty or 0) for material, qty in rows}


def calendar_lines(conn, controller, end_exclusive, mrp_elements, customers):
    sql = ("SELECT mrp_date, material, short_text, GROUP_CONCAT(DISTINCT customer_name), "
           "SUM(COALESCE(quantity, 0)) FROM requirements "
           "WHERE mrp_controller = ? AND mrp_date < ? AND COALESCE(quantity, 0) > 0")
    params = [controller, end_exclusive]
    if mrp_elements:
        sql += f" AND mrp_element IN ({marks(mrp_elements)})"
        params += mrp_elements
    if customers:
        sql += f" AND customer_name IN ({marks(customers)})"
        params += customers
    sql += " GROUP BY mrp_date, material, short_text ORDER BY material ASC, mrp_date ASC"
    return [tuple(r) for r in conn.execute(sql, params)]


def month_lines(conn, controller, year_month):
    return [tuple(r) for r in conn.execute(
        "SELECT mrp_date, material, short_text, SUM(quantity) AS qty FROM requirements "
        "WHERE mrp_controller = ? AND mrp_date LIKE ? AND quantity > 0 "
        "GROUP BY mrp_date, material, short_text ORDER BY material, mrp_date", (controller, f"{year_month}%"))]


def total(conn):
    return conn.execute("SELECT COUNT(*) FROM requirements").fetchone()[0]


def replace_all(conn, rows):
    conn.execute("DELETE FROM requirements")
    insert(conn, rows)
    return len(rows)


def insert(conn, rows):
    conn.executemany(f"INSERT INTO requirements ({', '.join(REQUIREMENT_COLUMNS)}) VALUES ({marks(REQUIREMENT_COLUMNS)})",
                     rows)


def delete_materials(conn, codes):
    for block in chunks(codes):
        conn.execute(f"DELETE FROM requirements WHERE material IN ({marks(block)})", block)


def materials(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT material FROM requirements WHERE material IS NOT NULL")]


CONTROLLER_TEXT = "UPPER(TRIM(COALESCE(mrp_controller, '')))"


def controller_codes(conn):
    return [r[0] or "" for r in conn.execute(f"SELECT DISTINCT {CONTROLLER_TEXT} FROM requirements")]


def delete_controllers(conn, codes):
    for block in chunks(codes):
        conn.execute(f"DELETE FROM requirements WHERE {CONTROLLER_TEXT} IN ({marks(block)})", block)


def controller_of_material(conn, code):
    row = conn.execute("SELECT COUNT(*), MAX(mrp_controller) FROM requirements WHERE material = ?", (code,)).fetchone()
    return (row[1] or "") if row and row[0] else None


def controller_of_materials(conn):
    return [(r[0], r[1]) for r in conn.execute(
        "SELECT material, MAX(mrp_controller) FROM requirements WHERE material IS NOT NULL GROUP BY material")]


def fingerprint(conn):
    return tuple(conn.execute("SELECT COUNT(*), SUM(quantity), MAX(id), MIN(mrp_date), MAX(mrp_date) "
                              "FROM requirements").fetchone())


def demand_by_month(conn, year, elements):
    return conn.execute(
        f"SELECT material, substr(mrp_date, 6, 2), SUM(quantity) FROM requirements "
        f"WHERE mrp_element COLLATE NOCASE IN ({marks(elements)}) AND quantity > 0 AND substr(mrp_date, 1, 4) = ? "
        f"GROUP BY material, substr(mrp_date, 6, 2)", list(elements) + [year]).fetchall()


def info_by_material(conn):
    return {r[0]: (r[1], r[2] or "") for r in conn.execute(
        "SELECT material, MAX(short_text), MAX(mrp_controller) FROM requirements GROUP BY material")}


def demand_years(conn, elements):
    return [(r[0], r[1]) for r in conn.execute(
        f"SELECT substr(mrp_date, 1, 4), SUM(quantity) FROM requirements WHERE mrp_element COLLATE NOCASE IN "
        f"({marks(elements)}) AND quantity > 0 AND mrp_date IS NOT NULL AND mrp_date != '' GROUP BY 1 ORDER BY 1",
        list(elements))]

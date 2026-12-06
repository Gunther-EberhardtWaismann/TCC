import sqlite3

from ..domain.stock_rules import FREE
from .batches import chunks, marks
from .filters import filters_sql

STOCK_COLUMNS = ("warehouse_no", "quant_no", "material", "plant", "storage_location", "batch",
                 "stock_category", "total_qty", "available_qty", "unit", "storage_type", "storage_bin")
COLUMNS = STOCK_COLUMNS


def free_stock(conn, codes, storage_locations=None):
    locations = [s for s in (storage_locations or []) if s]
    stock = {}
    for block in chunks(codes):
        sql = f"SELECT material, SUM(COALESCE(available_qty, 0)) FROM warehouse_stock WHERE material IN ({marks(block)})" \
              f" AND {FREE}"
        params = list(block)
        if locations:
            sql += f" AND storage_location IN ({marks(locations)})"
            params += locations
        for material, qty in conn.execute(sql + " GROUP BY material", params):
            stock[material] = float(qty or 0)
    return stock


def free_stock_all(conn, storage_locations=None):
    locations = [s for s in (storage_locations or []) if s]
    sql = f"SELECT material, SUM(COALESCE(available_qty, 0)) FROM warehouse_stock WHERE {FREE}"
    params = []
    if locations:
        sql += f" AND storage_location IN ({marks(locations)})"
        params = locations
    return {material: float(qty or 0) for material, qty in conn.execute(sql + " GROUP BY material", params)}


def storage_locations(conn):
    try:
        return [r[0] for r in conn.execute(
            "SELECT DISTINCT storage_location FROM warehouse_stock "
            "WHERE storage_location IS NOT NULL AND storage_location != '' ORDER BY storage_location")]
    except sqlite3.Error:
        return []


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM warehouse_stock").fetchone()[0]


def replace_all(conn, rows):
    conn.execute("DELETE FROM warehouse_stock")
    insert(conn, rows)
    return len(rows)


def insert(conn, rows):
    conn.executemany(f"INSERT OR REPLACE INTO warehouse_stock ({', '.join(STOCK_COLUMNS)}) "
                     f"VALUES ({marks(STOCK_COLUMNS)})", rows)


def delete_materials(conn, codes):
    for block in chunks(codes):
        conn.execute(f"DELETE FROM warehouse_stock WHERE material IN ({marks(block)})", block)


def count_filtered(conn, filters=None):
    clauses, params = filters_sql(filters, STOCK_COLUMNS)
    return conn.execute(f"SELECT COUNT(*) FROM warehouse_stock WHERE 1=1{clauses}", params).fetchone()[0]


def page(conn, limit, offset, filters=None, order_by=None, order_dir="ASC"):
    clauses, params = filters_sql(filters, STOCK_COLUMNS)
    order_by = order_by if order_by in STOCK_COLUMNS else "material"
    order_dir = "DESC" if str(order_dir).upper() == "DESC" else "ASC"
    return [dict(r) for r in conn.execute(
        f"SELECT * FROM warehouse_stock WHERE 1=1{clauses} ORDER BY {order_by} {order_dir} LIMIT ? OFFSET ?",
        params + [limit, offset])]


def materials(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT material FROM warehouse_stock WHERE material IS NOT NULL")]

import sqlite3
from types import MappingProxyType

QUERIES = MappingProxyType({
    "storage_location": "SELECT DISTINCT storage_location FROM sap_t001l UNION "
                        "SELECT DISTINCT storage_location FROM warehouse_stock ORDER BY 1",
    "mrp_controller": "SELECT DISTINCT mrp_controller FROM materials UNION "
                      "SELECT DISTINCT mrp_controller FROM requirements ORDER BY 1",
    "customer": "SELECT DISTINCT customer_name FROM requirements ORDER BY 1",
    "loop": "SELECT number FROM loops ORDER BY number",
    "machine": "SELECT code FROM machines ORDER BY code",
    "mrp_element": "SELECT DISTINCT mrp_element FROM requirements ORDER BY 1",
})


def distinct(conn, sql):
    try:
        return [str(r[0]).strip() for r in conn.execute(sql) if r[0] is not None and str(r[0]).strip()]
    except sqlite3.Error:
        return []


def options(conn, customers):
    found = {field: distinct(conn, sql) for field, sql in QUERIES.items()}
    found["customer"] = found["customer"][:customers]
    return found

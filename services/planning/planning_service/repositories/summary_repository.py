import sqlite3
from types import MappingProxyType

COUNTS = MappingProxyType({
    "materials": "SELECT COUNT(*) FROM materials",
    "machines": "SELECT COUNT(*) FROM machines WHERE active = 1",
    "loops": "SELECT COUNT(*) FROM loops",
    "parameters": "SELECT COUNT(*) FROM capacity_parameters",
    "stock": "SELECT COUNT(*) FROM warehouse_stock",
    "requirements": "SELECT COUNT(*) FROM requirements",
    "bom": "SELECT COUNT(*) FROM bom_links",
    "work_centers": "SELECT COUNT(*) FROM work_centers",
})


def counts(conn):
    found = {}
    for name, sql in COUNTS.items():
        try:
            found[name] = conn.execute(sql).fetchone()[0]
        except sqlite3.Error:
            found[name] = 0
    return found

import sqlite3

from .batches import chunks, marks


def rows_of(conn, sql):
    try:
        return [tuple(r) for r in conn.execute(sql).fetchall()]
    except sqlite3.OperationalError:
        return []


def sources(conn):
    return (rows_of(conn, "SELECT DISTINCT material FROM material_routings"),
            rows_of(conn, "SELECT plant, supply_area, storage_location, mrp_controller, description FROM sap_pvbe"),
            rows_of(conn, "SELECT plant, storage_location, name, exclude_flag FROM sap_t001l"),
            rows_of(conn, "SELECT material, supply_area, category, cycles FROM material_supply_area"))


def replace(conn, rows, allowed=None):
    if allowed is None:
        conn.execute("DELETE FROM material_supply_area")
    else:
        for block in chunks(sorted(allowed)):
            conn.execute(f"DELETE FROM material_supply_area WHERE material IN ({marks(block)})", block)
    conn.executemany("INSERT OR REPLACE INTO material_supply_area (material, supply_area, category, cycles) "
                     "VALUES (?, ?, ?, ?)", rows)


def area_pairs(conn):
    return rows_of(conn, "SELECT DISTINCT material, supply_area FROM material_supply_area")


def area_names(conn):
    return {str(code).strip().upper(): text or "" for code, text in
            rows_of(conn, "SELECT supply_area, MAX(description) FROM sap_pvbe GROUP BY supply_area") if code}


def area_counts(conn):
    return {str(code).strip().upper(): n for code, n in
            rows_of(conn, "SELECT supply_area, COUNT(DISTINCT material) FROM material_supply_area GROUP BY supply_area")
            if code}

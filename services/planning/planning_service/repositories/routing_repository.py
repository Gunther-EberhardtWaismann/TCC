import json
import sqlite3

import pandas as pd

from ..domain.stock_rules import FREE
from .batches import chunks, marks, sorted_blocks

BUILD_SOURCES = ("material_task_lists", "task_list_headers", "task_list_nodes", "operations", "operation_components",
                 "bom_items", "work_centers", "sap_mast")


def frame_of(conn, table):
    cursor = conn.execute(f"SELECT * FROM {table}")
    names = [d[0] for d in cursor.description]
    return pd.DataFrame.from_records([tuple(r) for r in cursor.fetchall()], columns=names, coerce_float=True)


def build_frames(conn):
    return {table: frame_of(conn, table) for table in BUILD_SOURCES}


def replace_table(conn, name, columns, rows):
    conn.execute(f"DELETE FROM {name}")
    conn.executemany(f"INSERT INTO {name} ({','.join(columns)}) VALUES ({marks(columns)})", rows)


def merge_descriptions(conn, name, columns, portuguese, fallback):
    conn.executemany(f"INSERT OR REPLACE INTO {name} ({','.join(columns)}) VALUES ({marks(columns)})", portuguese)
    conn.executemany(f"INSERT OR IGNORE INTO {name} ({','.join(columns)}) VALUES ({marks(columns)})", fallback)
    conn.execute("UPDATE materials SET description = (SELECT d.description FROM material_descriptions d "
                 "WHERE d.material = materials.material) WHERE COALESCE(TRIM(description), '') = '' "
                 "AND material IN (SELECT material FROM material_descriptions)")
    conn.execute("DELETE FROM sap_import_log WHERE sap_table = 'MARA'")


def replace_work_center_details(conn, rows):
    conn.execute("DELETE FROM work_center_details")
    conn.executemany("INSERT OR REPLACE INTO work_center_details (id, raw_json) VALUES (?, ?)", rows)


def log_import(conn, table, file_name, rows, stamp):
    conn.execute("INSERT OR REPLACE INTO sap_import_log (sap_table, file_name, rows, imported_at) VALUES (?, ?, ?, ?)",
                 (table, file_name, rows, stamp))


def import_log(conn):
    log = {r["sap_table"]: dict(r) for r in conn.execute("SELECT * FROM sap_import_log")}
    if "MARA" in log and "MAKT" not in log:
        log["MAKT"] = dict(log["MARA"], sap_table="MAKT")
    return log


def write_build(conn, tables, counters, as_of, stamp):
    for table, frame in tables:
        replace_table(conn, table, list(frame.columns), list(frame.itertuples(index=False, name=None)))
    conn.execute("INSERT OR REPLACE INTO bom_build (id, as_of, built_at, links, operations, materials) "
                 "VALUES (1, ?, ?, ?, ?, ?)", (as_of, stamp, counters["links"], counters["operations"],
                                               counters["materials"]))


def build_info(conn):
    row = conn.execute("SELECT * FROM bom_build WHERE id = 1").fetchone()
    return dict(row) if row else None


def routed(conn):
    return {r[0] for r in conn.execute("SELECT DISTINCT material FROM material_routings")}


def link_parents(conn):
    parents = {}
    for parent, component in conn.execute("SELECT DISTINCT parent_material, component FROM bom_links"):
        parents.setdefault(component, set()).add(parent)
    return parents


def replace_nominal_sizes(conn, sizes):
    conn.execute("DELETE FROM material_nominal_size")
    conn.executemany("INSERT INTO material_nominal_size (material, nominal_size, source, from_material) "
                     "VALUES (?, ?, ?, ?)", [(m, v[0], v[1], v[2]) for m, v in sizes.items()])


def nominal_summary(conn):
    count = conn.execute("SELECT COUNT(DISTINCT material) FROM material_routings").fetchone()[0]
    per_size = {r[0]: r[1] for r in conn.execute(
        "SELECT nominal_size, COUNT(*) FROM material_nominal_size GROUP BY nominal_size")}
    with_size = sum(per_size.values())
    return {"routed": count, "with_size": with_size, "without_size": count - with_size,
            "per_size": sorted(per_size.items())}


def nominal_sizes(conn, codes=None):
    sql = "SELECT material, nominal_size, source, from_material FROM material_nominal_size"
    if codes is None:
        rows = conn.execute(sql).fetchall()
    else:
        rows = [r for block in sorted_blocks(codes) for r in conn.execute(sql + f" WHERE material IN ({marks(block)})",
                                                                          block)]
    return {r[0]: {"size": r[1], "source": r[2], "from": r[3]} for r in rows}


def rows_for(conn, sql, order, codes):
    if codes is None:
        return conn.execute(f"{sql} ORDER BY {order}").fetchall()
    return sorted((r for block in sorted_blocks(codes)
                   for r in conn.execute(f"{sql} WHERE material IN ({marks(block)}) ORDER BY {order}", block)),
                  key=lambda r: r[0])


def routing_heads(conn, codes=None):
    return rows_for(conn, "SELECT material, group_no, group_counter FROM material_routings",
                    "material, CAST(group_counter AS INTEGER)", codes)


def operation_centers(conn, codes=None):
    return rows_for(conn, "SELECT material, group_no, group_counter, work_center FROM material_operations",
                    "material, op_no", codes)


def safe_rows(conn, sql):
    try:
        return conn.execute(sql).fetchall()
    except sqlite3.OperationalError:
        return []


DESCRIBED = ("SELECT material FROM materials WHERE TRIM(COALESCE(description, '')) != ''",
             "SELECT DISTINCT material FROM requirements WHERE TRIM(COALESCE(short_text, '')) != ''",
             "SELECT material FROM material_descriptions WHERE description != ''")
ROLES = (("BoM parent", "SELECT DISTINCT parent_material FROM bom_links"),
         ("BoM component", "SELECT DISTINCT component FROM bom_links"),
         ("Registered", "SELECT material FROM materials"),
         ("Stock", "SELECT DISTINCT material FROM warehouse_stock"),
         ("Requirements", "SELECT DISTINCT material FROM requirements"))


def described(conn):
    return {r[0] for sql in DESCRIBED for r in safe_rows(conn, sql)}


def roles(conn):
    return [(label, [r[0] for r in safe_rows(conn, sql)]) for label, sql in ROLES]


def routing_hints(conn):
    return {r[0]: r[1] for r in safe_rows(conn, "SELECT material, MAX(description) FROM material_routings "
                                                "WHERE description != '' GROUP BY material")}


def material_info(conn, codes):
    info = {c: {"loop_num": None, "machine": "", "stock": None, "routed": False} for c in codes}
    for block in chunks(codes):
        for material, loop_num, machine in conn.execute(
                f"SELECT m.material, m.loop_num, maq.code AS machine FROM materials m LEFT JOIN machines maq "
                f"ON m.machine_id = maq.id WHERE m.material IN ({marks(block)})", block):
            if (loop_num or 0) > 0:
                info[material].update(loop_num=loop_num, machine=machine or "")
        for material, qty in conn.execute(
                f"SELECT material, SUM(COALESCE(available_qty, 0)) AS q FROM warehouse_stock "
                f"WHERE material IN ({marks(block)}) AND {FREE} GROUP BY material", block):
            info[material]["stock"] = int(round(qty or 0))
        for (material,) in conn.execute(
                f"SELECT DISTINCT material FROM material_routings WHERE material IN ({marks(block)})", block):
            info[material]["routed"] = True
    return info


def one(conn, sql):
    return conn.execute(sql).fetchone()[0] or 0


def summary(conn):
    return {"parents": one(conn, "SELECT COUNT(DISTINCT parent_material) FROM bom_links"),
            "components": one(conn, "SELECT COUNT(DISTINCT component) FROM bom_links"),
            "relations": one(conn, "SELECT COUNT(*) FROM (SELECT 1 FROM bom_links GROUP BY parent_material, "
                                   "component) x"),
            "routed": one(conn, "SELECT COUNT(DISTINCT material) FROM material_routings"),
            "work_centers": one(conn, "SELECT COUNT(*) FROM work_centers")}


def mast_summary(conn):
    if not one(conn, "SELECT COUNT(*) FROM sap_mast"):
        return None
    return {"materials": one(conn, "SELECT COUNT(DISTINCT parent_material) FROM bom_links WHERE source = 'mast'"),
            "links": one(conn, "SELECT COUNT(*) FROM bom_links WHERE source = 'mast'"),
            "without_items": one(conn, "SELECT COUNT(DISTINCT material) FROM sap_mast WHERE material NOT IN "
                                       "(SELECT parent_material FROM bom_links)")}


def listed(conn, sql, args=()):
    return [dict(r) for r in conn.execute(sql, args)]


def material_detail(conn, code):
    return {
        "registered": listed(conn, "SELECT m.*, maq.code AS machine_code FROM materials m LEFT JOIN machines maq "
                                   "ON m.machine_id = maq.id WHERE m.material = ?", (code,)),
        "stock": listed(conn, f"SELECT storage_location, plant, SUM(total_qty) AS total_qty, "
                              f"SUM(CASE WHEN {FREE} THEN available_qty ELSE 0 END) AS available_qty, "
                              f"SUM(CASE WHEN {FREE} THEN 0 ELSE total_qty END) AS blocked_qty, COUNT(*) AS quants "
                              f"FROM warehouse_stock WHERE material = ? GROUP BY storage_location, plant "
                              f"ORDER BY storage_location", (code,)),
        "demand": listed(conn, "SELECT mrp_element, COUNT(*) AS lines, SUM(quantity) AS quantity, MIN(mrp_date) AS "
                               "first_date, MAX(mrp_date) AS last_date FROM requirements WHERE material = ? AND "
                               "quantity > 0 GROUP BY mrp_element ORDER BY quantity DESC", (code,)),
        "requirement_text": listed(conn, "SELECT MAX(short_text) AS t FROM requirements WHERE material = ?", (code,)),
        "routings": listed(conn, "SELECT * FROM material_routings WHERE material = ? ORDER BY "
                                 "CAST(group_counter AS INTEGER)", (code,)),
        "operations": listed(conn, "SELECT * FROM material_operations WHERE material = ? ORDER BY group_no, "
                                   "CAST(group_counter AS INTEGER), op_no", (code,)),
        "components": listed(conn, "SELECT group_counter, operation_no, work_center_id, work_center, component, "
                                   "quantity, unit, item_no FROM bom_links WHERE parent_material = ? ORDER BY "
                                   "CAST(group_counter AS INTEGER), operation_no, item_no", (code,)),
        "used_in": listed(conn, "SELECT parent_material, MIN(operation_no) AS operation_no, quantity, unit, "
                                "MIN(work_center) AS work_center FROM bom_links WHERE component = ? "
                                "GROUP BY parent_material, quantity, unit ORDER BY parent_material", (code,)),
    }


def work_centers(conn):
    return listed(conn, "SELECT w.*, (SELECT COUNT(*) FROM material_operations o WHERE o.work_center_id = w.id) "
                        "AS operations, (SELECT COUNT(DISTINCT o.material) FROM material_operations o "
                        "WHERE o.work_center_id = w.id) AS materials FROM work_centers w ORDER BY w.code")


def work_center(conn, code):
    row = conn.execute("SELECT * FROM work_centers WHERE code = ? ORDER BY valid_to DESC LIMIT 1", (code,)).fetchone()
    return dict(row) if row else None


def work_center_fields(conn, center_id):
    row = conn.execute("SELECT raw_json FROM work_center_details WHERE id = ?", (center_id,)).fetchone()
    return json.loads(row[0]) if row else {}


def center_operations(conn, center_id, search, limit, offset):
    like = f"%{search}%"
    where = "work_center_id = ?" + (" AND (material LIKE ? OR description LIKE ? OR op_no LIKE ?)" if search else "")
    args = [center_id] + ([like, like, like] if search else [])
    total = conn.execute(f"SELECT COUNT(*) FROM material_operations WHERE {where}", args).fetchone()[0]
    rows = listed(conn, f"SELECT o.*, m.description AS material_description, m.loop_num FROM (SELECT * FROM "
                        f"material_operations WHERE {where} ORDER BY material, group_no, op_no LIMIT ? OFFSET ?) o "
                        f"LEFT JOIN materials m ON m.material = o.material", args + [limit, offset])
    return total, rows


def center_stats(conn, center_id):
    stats = dict(conn.execute(
        "SELECT COUNT(*) AS operations, COUNT(DISTINCT material) AS materials, COUNT(DISTINCT group_no) AS routings, "
        "AVG(NULLIF(std_value_2, 0)) AS avg_std_2, AVG(NULLIF(std_value_1, 0)) AS avg_std_1, "
        "AVG(NULLIF(std_value_3, 0)) AS avg_std_3 FROM material_operations WHERE work_center_id = ?",
        (center_id,)).fetchone())
    controls = listed(conn, "SELECT control_key, COUNT(*) AS n FROM material_operations WHERE work_center_id = ? "
                            "GROUP BY control_key ORDER BY n DESC", (center_id,))
    return stats, controls


def machine_of_code(conn, code):
    row = conn.execute("SELECT id, code, loop_num FROM machines WHERE code = ?", (code,)).fetchone()
    return dict(row) if row else None

import json
import sqlite3

from ..domain.stock_rules import FREE

FINGERPRINT_SOURCES = (
    "SELECT material, description, family, mrp_controller, cycle_time, demand_{month}, machined_stock, treated_stock "
    "FROM materials ORDER BY material",
    "SELECT id, code, loop_num, active, nominal_capacity_minutes, oee_base FROM machines ORDER BY id",
    "SELECT number, family, mrp_controller FROM loops ORDER BY number",
    "SELECT * FROM machine_nominal_sizes ORDER BY 1, 2",
    "SELECT * FROM machine_subcategories ORDER BY 1, 2",
    "SELECT * FROM devices ORDER BY id",
    "SELECT * FROM device_machines ORDER BY 1, 2",
    "SELECT material, pieces_per_cart FROM materials ORDER BY material",
    "SELECT material, nominal_size FROM material_nominal_size ORDER BY material",
    "SELECT * FROM capacity_parameters WHERE evaluation_month = ? ORDER BY id",
    "SELECT machine_id, loop_num, date, produce, pot_minutes FROM pot_days WHERE evaluation_month = ? ORDER BY id",
    "SELECT COUNT(*), SUM(quantity), MAX(id), MIN(mrp_date), MAX(mrp_date) FROM requirements",
    "SELECT key, value FROM planning_settings WHERE key LIKE 'finished_%' ORDER BY key",
    "SELECT material, machine_id, cycle_time FROM material_cycle_times ORDER BY material, machine_id",
)
BALANCE_SOURCES = (
    f"SELECT COUNT(*), SUM(COALESCE(available_qty, 0)), MIN(quant_no), MAX(quant_no) FROM warehouse_stock WHERE {FREE}",
    "SELECT COUNT(*), SUM(COALESCE(quantity, 0)) FROM bom_links",
    "SELECT COUNT(*) FROM material_descriptions",
)


def fingerprint_rows(conn, month):
    for template in FINGERPRINT_SOURCES:
        sql = template.replace("{month}", month)
        args = (month,) if "evaluation_month" in sql else ()
        for row in conn.execute(sql, args):
            yield repr(tuple(row)).encode()
    for sql in BALANCE_SOURCES:
        try:
            for row in conn.execute(sql):
                yield repr(tuple(row)).encode()
        except sqlite3.Error:
            yield b"-"


def last_run(conn, month):
    row = conn.execute("SELECT fingerprint, at, summary FROM allocation_runs WHERE month = ?", (month,)).fetchone()
    return (row[0], row[1], json.loads(row[2])) if row else (None, None, None)


def split_rows(conn, month):
    return [tuple(r) for r in conn.execute(
        "SELECT material, machine_id, loop_num, share FROM material_machines WHERE month = ? "
        "ORDER BY material, share DESC", (month,))]


def material_sizes(conn):
    return {r[0]: int(r[1]) for r in conn.execute(
        "SELECT material, nominal_size FROM material_nominal_size WHERE nominal_size IS NOT NULL")}


def machine_sizes(conn):
    sizes = {}
    for mid, size in conn.execute("SELECT machine_id, nominal_size FROM machine_nominal_sizes"):
        sizes.setdefault(mid, set()).add(int(size))
    return sizes


def write(conn, month, result, print_, stamp, summary):
    conn.execute("DELETE FROM material_allocation WHERE month = ?", (month,))
    conn.execute("DELETE FROM material_machines WHERE month = ?", (month,))
    for material, shares in result.get("parts", {}).items():
        for machine_id, loop_num, share in shares:
            conn.execute("INSERT OR REPLACE INTO material_machines (month, material, machine_id, loop_num, share) "
                         "VALUES (?, ?, ?, ?, ?)", (month, material, machine_id, loop_num, share))
    for pool in result["pools"]:
        for item in pool["items"]:
            machine = next((m for m in pool["machines"] if m["code"] == item["machine"]), None)
            conn.execute("INSERT OR REPLACE INTO material_allocation (month, material, family, mrp_controller, "
                         "machine_id, loop_num, nominal_size, need, load_minutes, reason) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (month, item["material"], pool["family"], pool["controller"],
                          machine["id"] if machine else None, item["loop"] or 0, item["size"], item["need"],
                          item["minutes"], item["reason"]))
    for material in result["pooled"]:
        machine_id, loop_num = result["assign"].get(material, (0, 0))
        conn.execute("UPDATE materials SET machine_id = ?, loop_num = ? WHERE material = ?",
                     (machine_id, loop_num, material))
    conn.execute("INSERT OR REPLACE INTO allocation_runs (month, fingerprint, at, summary) VALUES (?, ?, ?, ?)",
                 (month, print_, stamp, json.dumps(summary, ensure_ascii=False)))

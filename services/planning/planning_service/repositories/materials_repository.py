from types import MappingProxyType

from .batches import chunks, marks

MATERIAL_SCOPE = MappingProxyType({"plant": "m.plant_id", "family": "m.family", "loop": "m.loop_num",
                                   "machine": "maq.code", "mrp_controller": "m.mrp_controller",
                                   "material": ("m.family", "m.mrp_controller")})

TOTAL_DEMAND = "(" + " + ".join(f"COALESCE(m.demand_{i:02d}, 0)" for i in range(1, 13)) + ")"
BASE_SQL = ("FROM materials m LEFT JOIN machines maq ON m.machine_id = maq.id "
            "LEFT JOIN material_nominal_size n ON n.material = m.material")
WITH_MACHINE = "SELECT m.*, maq.code AS machine_code FROM materials m LEFT JOIN machines maq ON m.machine_id = maq.id"


def count_where(conn, where, args):
    return conn.execute(f"SELECT COUNT(*) {BASE_SQL}{where}", args).fetchone()[0]


def page(conn, where, args, limit, offset):
    return [dict(r) for r in conn.execute(
        f"SELECT m.*, maq.code AS machine_code, n.nominal_size AS nominal_size, n.source AS nominal_source, "
        f"{TOTAL_DEMAND} AS total_demand {BASE_SQL}{where} ORDER BY m.material LIMIT ? OFFSET ?",
        args + [limit, offset])]


def overall(conn, scope):
    row = conn.execute(
        "SELECT COUNT(*) AS n, SUM(COALESCE(m.loop_num, 0) = 0 AND COALESCE(m.machine_id, 0) = 0 "
        f"AND {TOTAL_DEMAND} > 0) AS unassigned, SUM({TOTAL_DEMAND} > 0) AS with_demand {BASE_SQL} WHERE 1=1{scope[0]}",
        scope[1]).fetchone()
    return dict(row)


def controllers(conn):
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT mrp_controller FROM materials WHERE mrp_controller != '' ORDER BY mrp_controller")]


def controller_options(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT UPPER(TRIM(mrp_controller)) AS c FROM materials "
                                       "WHERE COALESCE(TRIM(mrp_controller), '') != '' ORDER BY 1")]


def codes(conn):
    return [r[0] for r in conn.execute("SELECT material FROM materials")]


def code_set(conn):
    return {r[0] for r in conn.execute("SELECT material FROM materials")}


def by_id(conn, material_id):
    row = conn.execute("SELECT * FROM materials WHERE id = ?", (material_id,)).fetchone()
    return dict(row) if row else None


def by_code(conn, code):
    row = conn.execute("SELECT * FROM materials WHERE material = ?", (code,)).fetchone()
    return dict(row) if row else None


def exists(conn, code):
    return conn.execute("SELECT 1 FROM materials WHERE material = ?", (code,)).fetchone() is not None


def insert(conn, data):
    keys = list(data)
    conn.execute(f"INSERT INTO materials ({','.join(keys)}) VALUES ({marks(keys)})", tuple(data[k] for k in keys))


def update(conn, material_id, data):
    sets = ", ".join(f"{k} = ?" for k in data)
    conn.execute(f"UPDATE materials SET {sets} WHERE id = ?", tuple(data.values()) + (material_id,))


def update_by_code(conn, code, data):
    sets = ", ".join(f"{k} = ?" for k in data)
    conn.execute(f"UPDATE materials SET {sets} WHERE material = ?", tuple(data.values()) + (code,))


def delete(conn, material_id):
    conn.execute("DELETE FROM material_cycle_times WHERE material IN (SELECT material FROM materials WHERE id = ?)",
                 (material_id,))
    conn.execute("DELETE FROM materials WHERE id = ?", (material_id,))


def set_cycle_time(conn, code, value):
    conn.execute("UPDATE materials SET cycle_time = ? WHERE material = ?", (value, code))


def insert_new(conn, code, text, family, cycle_time, controller=""):
    conn.execute("INSERT INTO materials (material, description, mrp_controller, family, tn, cycle_time, machine_id, "
                 "loop_num, pieces_per_cart, lot_size) VALUES (?, ?, ?, ?, '', ?, 0, 0, 1, 1)",
                 (code, text, controller, family, cycle_time))


def export_rows(conn, scope):
    return [dict(r) for r in conn.execute(f"{WITH_MACHINE} WHERE 1=1{scope[0]} ORDER BY m.material", scope[1])]


def all_with_machine(conn):
    return [dict(r) for r in conn.execute(f"{WITH_MACHINE} ORDER BY m.material")]


def by_machine(conn, machine_id):
    return [dict(r) for r in conn.execute("SELECT * FROM materials WHERE machine_id = ? ORDER BY material",
                                          (machine_id,))]


def by_loop(conn, loop_num):
    return [dict(r) for r in conn.execute(f"{WITH_MACHINE} WHERE m.loop_num = ? ORDER BY m.material", (loop_num,))]


def by_codes(conn, wanted):
    rows = []
    for block in chunks(wanted):
        rows += [dict(r) for r in conn.execute(f"SELECT * FROM materials WHERE material IN ({marks(block)})", block)]
    return rows


def api_of_loop(conn, number):
    return [dict(r) for r in conn.execute(
        "SELECT m.id, m.material, m.description, m.family, m.tn, m.cycle_time, m.pieces_per_cart, "
        "maq.code AS machine_code FROM materials m LEFT JOIN machines maq ON m.machine_id = maq.id "
        "WHERE m.loop_num = ? ORDER BY m.material", (number,))]


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0]


def renumber_loop(conn, old, new):
    for table in ("machines", "materials", "capacity_parameters", "pot_days"):
        conn.execute(f"UPDATE {table} SET loop_num = ? WHERE loop_num = ?", (new, old))


def links(conn):
    return {r[0]: (int(r[1] or 0), int(r[2] or 0)) for r in conn.execute(
        "SELECT material, machine_id, loop_num FROM materials")}


def set_link(conn, code, machine_id, loop_num):
    conn.execute("UPDATE materials SET machine_id = ?, loop_num = ? WHERE material = ?", (machine_id, loop_num, code))


def candidates(conn, month):
    return [dict(r) for r in conn.execute(
        "SELECT material, description, family, mrp_controller, cycle_time, machine_id, loop_num, pieces_per_cart, "
        f"machined_stock, treated_stock, demand_{month} FROM materials")]


def family_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, family FROM materials")}


def family_and_controller(conn, code):
    row = conn.execute("SELECT family, mrp_controller FROM materials WHERE material = ?", (code,)).fetchone()
    return (row[0], row[1]) if row else (None, None)


def department_source(conn, code):
    row = conn.execute("SELECT family, mrp_controller FROM materials WHERE material = ?", (code,)).fetchone()
    return (row[0], row[1]) if row else None


def department_sources(conn):
    return [(r[0], r[1], r[2]) for r in conn.execute("SELECT material, family, mrp_controller FROM materials")]


def controller_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, mrp_controller FROM materials")}


def machine_families(conn):
    return {r[0]: r[1] for r in conn.execute(
        "SELECT machine_id, MAX(family) FROM materials WHERE machine_id > 0 AND COALESCE(family, '') != '' "
        "GROUP BY machine_id")}


def reference_rows(conn):
    return [[r[0], r[1], r[2], r[3], r[4]] for r in conn.execute(
        "SELECT material, description, cycle_time, family, machine_id FROM materials ORDER BY material")]


def demand_reference_rows(conn):
    found = []
    for r in conn.execute("SELECT material, demand_01, demand_02, demand_03, demand_04, demand_05, demand_06, demand_07, "
                          "demand_08, demand_09, demand_10, demand_11, demand_12 FROM materials ORDER BY material"):
        values = [float(v or 0) for v in tuple(r)[1:13]]
        if r[0] and any(v > 0 for v in values):
            found.append([r[0]] + values)
    return found


def sizes_in_use(conn):
    result = {}
    for machine_id, size, n in conn.execute(
            "SELECT m.machine_id, n.nominal_size AS size, COUNT(*) AS n FROM materials m "
            "JOIN material_nominal_size n ON n.material = m.material "
            "WHERE m.machine_id > 0 GROUP BY m.machine_id, n.nominal_size"):
        result.setdefault(machine_id, {})[size] = n
    return result


def demand_columns(conn, month_columns):
    cols = ", ".join(month_columns)
    return [dict(r) for r in conn.execute(f"SELECT id, material, family, {cols} FROM materials")]


def filter_where(f, term_list, disc_codes, scope):
    where, args = [], []
    if term_list:
        parts = []
        for term in term_list:
            parts.append("(UPPER(m.material) LIKE ? OR UPPER(m.description) LIKE ?)")
            args += [f"%{term}%", f"%{term}%"]
        where.append("(" + " OR ".join(parts) + ")")
    if f["size"] == "none":
        where.append("n.nominal_size IS NULL")
    elif f["size"].isdigit():
        where.append("n.nominal_size = ?")
        args.append(int(f["size"]))
    if f["assign"] == "unassigned":
        where.append("COALESCE(m.loop_num, 0) = 0 AND COALESCE(m.machine_id, 0) = 0")
    elif f["assign"] == "assigned":
        where.append("(COALESCE(m.loop_num, 0) > 0 OR COALESCE(m.machine_id, 0) > 0)")
    if f["loop"].isdigit():
        where.append("m.loop_num = ?")
        args.append(int(f["loop"]))
    if f["machine"].isdigit():
        where.append("m.machine_id = ?")
        args.append(int(f["machine"]))
    if f["mrp"]:
        where.append("m.mrp_controller = ?")
        args.append(f["mrp"])
    if f.get("aap"):
        where.append("m.material IN (SELECT material FROM material_supply_area WHERE supply_area = ?) "
                     "AND m.material IN (SELECT material FROM material_routings)")
        args.append(f["aap"])
    if disc_codes is not None:
        where.append(f"m.material IN ({marks(disc_codes)})" if disc_codes else "0")
        args += list(disc_codes)
    if f["demand"] == "with":
        where.append(TOTAL_DEMAND + " > 0")
    elif f["demand"] == "without":
        where.append(TOTAL_DEMAND + " = 0")
    if scope[0]:
        where.append(scope[0][5:])
        args += scope[1]
    return (" WHERE " + " AND ".join(where)) if where else "", args


def insert_from_demand(conn, material, description, controller, family):
    conn.execute("INSERT INTO materials (material, description, mrp_controller, family, tn, cycle_time, machine_id, "
                 "loop_num, pieces_per_cart, lot_size) VALUES (?, ?, ?, ?, '', 0, 0, 0, 1, 1)",
                 (material, description, controller, family))


def without_description(conn):
    return [r[0] for r in conn.execute("SELECT material FROM materials WHERE TRIM(COALESCE(description, '')) = ''")]


def set_description(conn, material, text):
    conn.execute("UPDATE materials SET description = ? WHERE material = ?", (text, material))


def set_demands(conn, rows):
    sets = ", ".join(f"demand_{m:02d} = ?" for m in range(1, 13))
    conn.executemany(f"UPDATE materials SET {sets} WHERE material = ?", rows)

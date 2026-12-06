from types import MappingProxyType

MACHINE_SCOPE = MappingProxyType({"plant": "plant_id", "machine": "code", "loop": "loop_num", "machine_id": "id"})


def active(conn, loop_num=None):
    if loop_num:
        return [dict(r) for r in conn.execute("SELECT * FROM machines WHERE loop_num = ? AND active = 1 ORDER BY code",
                                              (loop_num,))]
    return [dict(r) for r in conn.execute("SELECT * FROM machines WHERE active = 1 ORDER BY loop_num, code")]


def by_id(conn, machine_id):
    row = conn.execute("SELECT * FROM machines WHERE id = ?", (machine_id,)).fetchone()
    return dict(row) if row else None


def listing(conn, scope=("", [])):
    return [dict(r) for r in conn.execute(f"SELECT * FROM machines WHERE 1=1{scope[0]} ORDER BY id", scope[1])]


def choices(conn):
    return [dict(r) for r in conn.execute("SELECT id, code, loop_num FROM machines ORDER BY code")]


def summaries(conn):
    return [dict(r) for r in conn.execute("SELECT id, code, description, loop_num FROM machines ORDER BY code")]


def active_summaries(conn):
    return [dict(r) for r in conn.execute(
        "SELECT id, code, description, loop_num FROM machines WHERE active = 1 ORDER BY code")]


def with_state(conn):
    return [dict(r) for r in conn.execute("SELECT id, code, description, loop_num, active FROM machines ORDER BY code")]


def ids(conn):
    return [r[0] for r in conn.execute("SELECT id FROM machines")]


def codes(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, code FROM machines")}


def by_code(conn):
    return {r["code"]: dict(r) for r in conn.execute("SELECT id, code, loop_num FROM machines")}


def code_set(conn):
    return {r[0] for r in conn.execute("SELECT code FROM machines")}


def base_oee(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, oee_base FROM machines")}


def loop_by_id(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, loop_num FROM machines")}


def code_taken(conn, code, machine_id=None):
    row = conn.execute("SELECT id FROM machines WHERE code = ?", (code,)).fetchone()
    return bool(row) and row[0] != machine_id


def insert(conn, data, plant_id):
    conn.execute("INSERT INTO machines (code, description, loop_num, nominal_capacity_minutes, oee_base, plant_id, "
                 "department_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (data["code"], data["description"], data["loop_num"], data["nominal_capacity_minutes"],
                  data["oee_base"], plant_id, data.get("department_id") or None))


def update(conn, machine_id, data):
    conn.execute("UPDATE machines SET code = ?, description = ?, loop_num = ?, nominal_capacity_minutes = ?, "
                 "oee_base = ? WHERE id = ?", (data["code"], data["description"], data["loop_num"],
                                               data["nominal_capacity_minutes"], data["oee_base"], machine_id))


def delete(conn, machine_id):
    conn.execute("DELETE FROM machines WHERE id = ?", (machine_id,))
    conn.execute("DELETE FROM machine_nominal_sizes WHERE machine_id = ?", (machine_id,))
    conn.execute("DELETE FROM machine_setup_times WHERE machine_id = ?", (machine_id,))
    conn.execute("DELETE FROM material_cycle_times WHERE machine_id = ?", (machine_id,))


def of_loop(conn, number):
    return [dict(r) for r in conn.execute("SELECT * FROM machines WHERE loop_num = ? ORDER BY code", (number,))]


def active_of_loop(conn, number):
    return [dict(r) for r in conn.execute(
        "SELECT code, description FROM machines WHERE loop_num = ? AND active = 1 ORDER BY code", (number,))]


def count_active_of_loop(conn, number):
    return conn.execute("SELECT COUNT(*) FROM machines WHERE loop_num = ? AND active = 1", (number,)).fetchone()[0]


def deactivate_loop(conn, number):
    conn.execute("UPDATE machines SET active = 0 WHERE loop_num = ?", (number,))


def api_of_loop(conn, number):
    return [dict(r) for r in conn.execute(
        "SELECT id, code, description, nominal_capacity_minutes, oee_base, active FROM machines "
        "WHERE loop_num = ? ORDER BY code", (number,))]


def count_active(conn):
    return conn.execute("SELECT COUNT(*) FROM machines WHERE active = 1").fetchone()[0]


def pooled(conn):
    return [dict(r) for r in conn.execute(
        "SELECT m.id, m.code, m.loop_num, m.nominal_capacity_minutes, m.oee_base, l.family, l.mrp_controller, "
        "l.description AS loop_description FROM machines m JOIN loops l ON l.number = m.loop_num "
        "WHERE m.active = 1 AND COALESCE(m.loop_num, 0) > 0")]


def reference_rows(conn):
    return [[r[0], r[1], r[2], r[3], r[4], r[5], r[6]] for r in conn.execute(
        "SELECT id, code, description, loop_num, active, plant_id, oee_base FROM machines ORDER BY id")]


def nominal_size_lists(conn):
    result = {}
    for machine_id, size in conn.execute(
            "SELECT machine_id, nominal_size FROM machine_nominal_sizes ORDER BY nominal_size"):
        result.setdefault(machine_id, []).append(size)
    return result


def code_and_oee(conn, machine_id):
    row = conn.execute("SELECT code, oee_base FROM machines WHERE id = ?", (machine_id,)).fetchone()
    return dict(row) if row else {}


def nominal_minutes(conn, machine_id):
    row = conn.execute("SELECT nominal_capacity_minutes FROM machines WHERE id = ?", (machine_id,)).fetchone()
    return row[0] if row else None


def department_by_id(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, department_id FROM machines WHERE department_id > 0")}


def set_department(conn, machine_id, department_id):
    conn.execute("UPDATE machines SET department_id = ? WHERE id = ?", (department_id or None, machine_id))

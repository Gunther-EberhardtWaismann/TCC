def of_material(conn, code):
    return [dict(r) for r in conn.execute(
        "SELECT t.machine_id, k.code, t.cycle_time FROM material_cycle_times t JOIN machines k ON k.id = t.machine_id "
        "WHERE t.material = ? ORDER BY k.code", (code,))]


def save_material(conn, code, values, allowed):
    for machine_id in sorted(allowed):
        conn.execute("DELETE FROM material_cycle_times WHERE material = ? AND machine_id = ?", (code, machine_id))
    for machine_id, value in sorted(values.items()):
        set_one(conn, code, machine_id, value)


def set_one(conn, code, machine_id, value):
    conn.execute("INSERT OR REPLACE INTO material_cycle_times (material, machine_id, cycle_time) VALUES (?, ?, ?)",
                 (code, machine_id, value))


def forget_material(conn, code):
    conn.execute("DELETE FROM material_cycle_times WHERE material = ?", (code,))


def forget_machine(conn, machine_id):
    conn.execute("DELETE FROM material_cycle_times WHERE machine_id = ?", (machine_id,))


def by_material(conn):
    found = {}
    for material, machine_id, value in conn.execute(
            "SELECT material, machine_id, cycle_time FROM material_cycle_times WHERE cycle_time > 0"):
        found.setdefault(material, {})[int(machine_id)] = float(value)
    return found


def reference_rows(conn):
    return [[r[0], int(r[1]), float(r[2])] for r in conn.execute(
        "SELECT material, machine_id, cycle_time FROM material_cycle_times WHERE cycle_time > 0 "
        "ORDER BY material, machine_id")]

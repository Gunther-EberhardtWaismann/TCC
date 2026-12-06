CHUNK = 500


def cycle_times(conn, codes, machine_id=None):
    codes = sorted({c for c in codes if c})
    result = dict.fromkeys(codes, 0.0)
    for i in range(0, len(codes), CHUNK):
        chunk = codes[i:i + CHUNK]
        marks = ",".join("?" * len(chunk))
        for r in conn.execute(f"SELECT material, cycle_time FROM ref_materials WHERE material IN ({marks})", chunk):
            result[r["material"]] = float(r["cycle_time"] or 0)
    if machine_id and codes:
        for r in conn.execute("SELECT material, cycle_time FROM ref_cycle_times WHERE machine_id = ? AND cycle_time > 0",
                              (machine_id,)):
            if r["material"] in result:
                result[r["material"]] = float(r["cycle_time"])
    return result


def cycle_times_by_machine(conn, by_machine):
    general = cycle_times(conn, [code for codes in by_machine.values() for code in codes])
    own = {}
    for r in conn.execute("SELECT material, machine_id, cycle_time FROM ref_cycle_times WHERE cycle_time > 0"):
        own.setdefault(int(r["machine_id"]), {})[r["material"]] = float(r["cycle_time"])
    return {machine_id: {code: own.get(machine_id, {}).get(code) or general.get(code, 0.0) for code in set(codes) if code}
            for machine_id, codes in by_machine.items()}


def part_numbers(conn, machine_id):
    rows = conn.execute(
        "SELECT m.material, m.description, COALESCE(t.cycle_time, m.cycle_time) AS cycle_time, m.disc_label "
        "FROM ref_materials m LEFT JOIN ref_cycle_times t ON t.material = m.material AND t.machine_id = ? "
        "WHERE m.machine_id = ? OR t.machine_id IS NOT NULL ORDER BY m.material", (machine_id, machine_id)).fetchall()
    if not rows:
        rows = conn.execute("SELECT material, description, cycle_time, disc_label FROM ref_materials WHERE cycle_time > 0 "
                            "ORDER BY material LIMIT 3000").fetchall()
    return [dict(r) for r in rows]


def machine_cycle_times(conn):
    return {(str(r[0]).upper(), str(r[1])): float(r[2]) for r in conn.execute(
        "SELECT t.material, k.code, t.cycle_time FROM ref_cycle_times t JOIN ref_machines k ON k.id = t.machine_id "
        "WHERE t.cycle_time > 0")}


def general_cycle_times(conn):
    return {str(r[0]).upper(): float(r[1]) for r in conn.execute(
        "SELECT material, cycle_time FROM ref_materials WHERE cycle_time > 0")}


def registered_machines(conn):
    return {str(r[0]).upper(): str(r[1]) for r in conn.execute(
        "SELECT m.material, k.code FROM ref_materials m JOIN ref_machines k ON k.id = m.machine_id")}

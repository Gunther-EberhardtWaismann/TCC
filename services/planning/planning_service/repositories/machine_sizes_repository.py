def allowed(conn):
    result = {}
    for machine_id, size in conn.execute(
            "SELECT machine_id, nominal_size FROM machine_nominal_sizes ORDER BY nominal_size"):
        result.setdefault(machine_id, []).append(size)
    return result


def setup_counts(conn):
    return {r[0]: r[1] for r in conn.execute(
        "SELECT t.machine_id, COUNT(*) AS n FROM machine_setup_times t JOIN machine_nominal_sizes a "
        "ON a.machine_id = t.machine_id AND a.nominal_size = t.from_size JOIN machine_nominal_sizes b "
        "ON b.machine_id = t.machine_id AND b.nominal_size = t.to_size WHERE t.from_size != t.to_size "
        "GROUP BY t.machine_id")}


def material_sizes(conn):
    result = {}
    for machine_id, size, count in conn.execute(
            "SELECT m.machine_id, n.nominal_size AS size, COUNT(*) AS n FROM materials m JOIN material_nominal_size n "
            "ON n.material = m.material WHERE m.machine_id > 0 GROUP BY m.machine_id, n.nominal_size"):
        result.setdefault(machine_id, {})[size] = count
    return result


def replace_sizes(conn, machine_ids, pairs, everything):
    if everything:
        conn.execute("DELETE FROM machine_nominal_sizes")
    else:
        conn.executemany("DELETE FROM machine_nominal_sizes WHERE machine_id = ?", [(i,) for i in machine_ids])
    conn.executemany("INSERT INTO machine_nominal_sizes (machine_id, nominal_size) VALUES (?, ?)", pairs)


def replace_tags(conn, machine_ids, pairs):
    conn.executemany("DELETE FROM machine_subcategories WHERE machine_id = ?", [(i,) for i in machine_ids])
    conn.executemany("INSERT INTO machine_subcategories (machine_id, subcategory) VALUES (?, ?)", pairs)


def setup_times(conn, machine_id):
    return {(r[0], r[1]): r[2] for r in conn.execute(
        "SELECT from_size, to_size, minutes FROM machine_setup_times WHERE machine_id = ?", (machine_id,))}


def replace_setup(conn, machine_id, rows):
    conn.execute("DELETE FROM machine_setup_times WHERE machine_id = ?", (machine_id,))
    conn.executemany("INSERT INTO machine_setup_times (machine_id, from_size, to_size, minutes) VALUES (?, ?, ?, ?)",
                     rows)


def other_machines(conn, machine_id):
    return [dict(r) for r in conn.execute("SELECT id, code FROM machines WHERE id != ? ORDER BY code", (machine_id,))]

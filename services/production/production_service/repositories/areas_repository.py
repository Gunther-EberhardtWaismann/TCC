def of_machine(conn, machine_id):
    row = conn.execute("SELECT a.* FROM areas a JOIN area_machines m ON m.area_id = a.id WHERE m.machine_id = ?",
                       (machine_id,)).fetchone()
    return dict(row) if row else None


def in_scope(conn, scope, args):
    return [dict(a) for a in conn.execute(f"SELECT * FROM areas WHERE 1=1{scope} ORDER BY name", args)]


def add(conn, name, description, pdcl, family, plant_id, department_id=None):
    conn.execute("INSERT OR IGNORE INTO areas (name, description, pdcl, family, plant_id, department_id) "
                 "VALUES (?, ?, ?, ?, ?, ?)", (name, description, pdcl, family, plant_id, department_id or None))


def update(conn, area_id, name, description, pdcl):
    conn.execute("UPDATE areas SET name = ?, description = ?, pdcl = ? WHERE id = ?", (name, description, pdcl, area_id))


def set_family(conn, area_id, family):
    conn.execute("UPDATE areas SET family = ? WHERE id = ?", (family, area_id))


def set_department(conn, area_id, department_id):
    conn.execute("UPDATE areas SET department_id = ? WHERE id = ?", (department_id or None, area_id))


def by_id(conn, area_id):
    row = conn.execute("SELECT * FROM areas WHERE id = ?", (area_id,)).fetchone()
    return dict(row) if row else None


def delete(conn, area_id):
    conn.execute("DELETE FROM area_machines WHERE area_id = ?", (area_id,))
    conn.execute("DELETE FROM areas WHERE id = ?", (area_id,))


def machine_ids(conn, area_id):
    return [r[0] for r in conn.execute("SELECT machine_id FROM area_machines WHERE area_id = ?", (area_id,)).fetchall()]


def unassign_all(conn, area_id):
    conn.execute("DELETE FROM area_machines WHERE area_id = ?", (area_id,))


def unassign_machine(conn, machine_id):
    conn.execute("DELETE FROM area_machines WHERE machine_id = ?", (machine_id,))


def assign(conn, machine_id, area_id):
    conn.execute("INSERT OR REPLACE INTO area_machines (machine_id, area_id) VALUES (?, ?)", (machine_id, area_id))


def names(conn):
    return [r[0] for r in conn.execute("SELECT name FROM areas")]


def names_with_pdcl(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT name, pdcl FROM areas")]


def pdcls(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT pdcl FROM areas")]


def names_with_family(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT name, family FROM areas")]


def department_rows(conn):
    return [(r[0], r[1], r[2]) for r in conn.execute("SELECT name, family, department_id FROM areas")]


def machine_links(conn):
    return [tuple(r) for r in conn.execute("SELECT a.id, a.name, a.pdcl, am.machine_id FROM areas a "
                                           "LEFT JOIN area_machines am ON am.area_id = a.id")]


def by_machine_code(conn):
    found = {}
    for code, name, pdcl in conn.execute("SELECT m.code, a.name, a.pdcl FROM areas a "
                                         "JOIN area_machines am ON am.area_id = a.id "
                                         "JOIN ref_machines m ON m.id = am.machine_id ORDER BY a.id"):
        found[str(code).strip()] = (name or "", pdcl or "")
    return found


def family_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, family FROM areas")}


def department_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, department_id FROM areas WHERE department_id > 0")}


def machine_area_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT machine_id, area_id FROM area_machines")}


def org_rows(conn):
    rows = {r["id"]: dict(r, machines=[]) for r in conn.execute(
        "SELECT id, name, pdcl, family, department_id FROM areas ORDER BY name")}
    for machine_id, area_id in conn.execute("SELECT machine_id, area_id FROM area_machines ORDER BY machine_id"):
        if area_id in rows:
            rows[area_id]["machines"].append(machine_id)
    return list(rows.values())

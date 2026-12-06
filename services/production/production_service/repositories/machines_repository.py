def find(conn, machine_id):
    row = conn.execute("SELECT * FROM ref_machines WHERE id = ?", (machine_id,)).fetchone()
    return dict(row) if row else None


def active_in_scope(conn, scope, args):
    return [dict(m) for m in conn.execute("SELECT id, code, description, loop_num FROM ref_machines "
                                          f"WHERE (active = 1 OR active IS NULL){scope} ORDER BY code", args)]


def oee_targets(conn):
    return {str(r[0]).strip().upper(): float(r[1]) for r in conn.execute(
        "SELECT code, oee_base FROM ref_machines WHERE code IS NOT NULL AND oee_base IS NOT NULL") if str(r[0]).strip()}


def codes_list(conn):
    return [dict(m) for m in conn.execute("SELECT id, code FROM ref_machines ORDER BY code")]


def codes_by_id(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, code FROM ref_machines")}


def with_areas(conn):
    return [dict(m) for m in conn.execute(
        "SELECT m.id, m.code, m.description, am.area_id FROM ref_machines m "
        "LEFT JOIN area_machines am ON am.machine_id = m.id ORDER BY m.code")]


def of_area(conn, area_id):
    return [dict(m) for m in conn.execute(
        "SELECT m.id, m.code FROM ref_machines m JOIN area_machines am ON am.machine_id = m.id "
        "WHERE am.area_id = ? ORDER BY m.code", (area_id,))]


def registered_with_areas(conn):
    registered = {}
    for code, description, area, pdcl in conn.execute(
            "SELECT m.code, m.description, a.name, a.pdcl FROM ref_machines m "
            "LEFT JOIN area_machines am ON am.machine_id = m.id LEFT JOIN areas a ON a.id = am.area_id"):
        if code is not None and str(code).strip():
            registered[str(code).strip()] = (description or "", area or "", pdcl or "")
    return registered

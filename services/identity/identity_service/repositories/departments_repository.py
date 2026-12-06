def code_taken(conn, code, other_than=None):
    if other_than is None:
        return conn.execute("SELECT 1 FROM departments WHERE UPPER(code) = ?", (code.upper(),)).fetchone() is not None
    return conn.execute("SELECT 1 FROM departments WHERE UPPER(code) = ? AND id != ?",
                        (code.upper(), other_than)).fetchone() is not None


def get(conn, department_id):
    row = conn.execute("SELECT * FROM departments WHERE id = ?", (department_id,)).fetchone()
    return dict(row) if row else None


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0]


def add(conn, plant_id, code, name):
    return conn.execute("INSERT INTO departments (plant_id, code, name) VALUES (?, ?, ?)",
                        (plant_id, code, name)).lastrowid


def save(conn, department_id, plant_id, code, name, active):
    conn.execute("UPDATE departments SET plant_id = ?, code = ?, name = ?, active = ? WHERE id = ?",
                 (plant_id, code, name, active, department_id))


def make_default(conn, department_id):
    conn.execute("UPDATE departments SET is_default = 0 WHERE id != ?", (department_id,))
    conn.execute("UPDATE departments SET is_default = 1 WHERE id = ?", (department_id,))


def clear_default(conn):
    conn.execute("UPDATE departments SET is_default = 0")


def delete(conn, department_id):
    conn.execute("DELETE FROM mrp_controllers WHERE department_id = ?", (department_id,))
    conn.execute("DELETE FROM departments WHERE id = ?", (department_id,))


def family_count(conn, department_id):
    return conn.execute("SELECT COUNT(*) FROM families WHERE department_id = ?", (department_id,)).fetchone()[0]


def family(conn, code):
    row = conn.execute("SELECT * FROM families WHERE code = ?", (code,)).fetchone()
    return dict(row) if row else None


def family_codes(conn):
    return {r[0] for r in conn.execute("SELECT code FROM families")}


def family_name_taken(conn, name, other_than=""):
    return conn.execute("SELECT 1 FROM families WHERE UPPER(name) = ? AND code != ?",
                        (name.upper(), other_than)).fetchone() is not None


def add_family(conn, code, name, department_id, sort_order):
    conn.execute("INSERT INTO families (code, name, department_id, sort_order) VALUES (?, ?, ?, ?)",
                 (code, name, department_id, sort_order))


def save_family(conn, code, name, department_id, sort_order, active):
    conn.execute("UPDATE families SET name = ?, department_id = ?, sort_order = ?, active = ? WHERE code = ?",
                 (name, department_id, sort_order, active, code))


def delete_family(conn, code):
    conn.execute("DELETE FROM families WHERE code = ?", (code,))


def next_sort_order(conn):
    found = conn.execute("SELECT MAX(sort_order) FROM families").fetchone()[0]
    return (int(found or 0) // 10 + 1) * 10


def assign_controller(conn, code, department_id):
    conn.execute("DELETE FROM mrp_controllers WHERE code = ?", (code,))
    conn.execute("INSERT INTO mrp_controllers (code, department_id) VALUES (?, ?)", (code, department_id))


def release_controller(conn, code):
    conn.execute("DELETE FROM mrp_controllers WHERE code = ?", (code,))


def groups_using(conn, department_id):
    found = []
    for row in conn.execute("SELECT id, name, departments FROM app_groups"):
        ids = {x.strip() for x in str(row["departments"] or "").split(",")}
        if str(department_id) in ids:
            found.append(row["name"])
    return found

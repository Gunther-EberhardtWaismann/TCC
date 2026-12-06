def count_active(conn):
    return conn.execute("SELECT COUNT(*) FROM app_groups WHERE active = 1").fetchone()[0]


def name_taken(conn, name, other_than=None):
    if other_than is None:
        return conn.execute("SELECT 1 FROM app_groups WHERE UPPER(name) = ?", (name.upper(),)).fetchone() is not None
    return conn.execute("SELECT 1 FROM app_groups WHERE UPPER(name) = ? AND id != ?",
                        (name.upper(), other_than)).fetchone() is not None


def create(conn, values):
    return conn.execute("INSERT INTO app_groups (name, description, entra_id, operator, families, departments, "
                        "all_families) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (values["name"], values["description"], values["entra_id"], values["operator"],
                         values["families"], values.get("departments") or "", values.get("all_families") or 0)).lastrowid


def get(conn, gid):
    row = conn.execute("SELECT * FROM app_groups WHERE id = ?", (gid,)).fetchone()
    return dict(row) if row else None


def update(conn, gid, values):
    conn.execute("UPDATE app_groups SET name = ?, description = ?, entra_id = ?, superadmin = ?, operator = ?, "
                 "families = ?, departments = ?, all_families = ?, active = ? WHERE id = ?",
                 (values["name"], values["description"], values["entra_id"], values["superadmin"], values["operator"],
                  values["families"], values.get("departments") or "", values.get("all_families") or 0,
                  values["active"], gid))


def delete(conn, gid):
    conn.execute("DELETE FROM app_groups WHERE id = ?", (gid,))


def set_entra(conn, gid, code):
    conn.execute("UPDATE app_groups SET entra_id = ? WHERE id = ?", (code, gid))

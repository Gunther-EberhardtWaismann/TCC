from types import MappingProxyType

PARAMETER_SCOPE = MappingProxyType({"plant": "m.plant_id", "machine": "m.code", "loop": "p.loop_num",
                                    "machine_id": "p.machine_id"})


def find(conn, machine_id, loop_num, month):
    row = conn.execute("SELECT * FROM capacity_parameters WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ?",
                       (machine_id, loop_num, month)).fetchone()
    return dict(row) if row else None


def by_id(conn, parameter_id):
    row = conn.execute("SELECT * FROM capacity_parameters WHERE id = ?", (parameter_id,)).fetchone()
    return dict(row) if row else None


def with_codes(conn, scope=("", [])):
    return [dict(r) for r in conn.execute(
        "SELECT p.*, m.code AS machine_code FROM capacity_parameters p JOIN machines m ON p.machine_id = m.id "
        f"WHERE 1=1{scope[0]} ORDER BY p.id", scope[1])]


def all_with_codes(conn):
    return [dict(r) for r in conn.execute(
        "SELECT pc.*, m.code AS machine_code FROM capacity_parameters pc JOIN machines m ON pc.machine_id = m.id "
        "ORDER BY pc.loop_num, m.code, pc.evaluation_month")]


def of_loop(conn, number):
    return [dict(r) for r in conn.execute(
        "SELECT p.id, p.evaluation_month, p.pot_days, p.pot_total, p.oee_without_setup, p.max_pull, "
        "m.code AS machine_code FROM capacity_parameters p JOIN machines m ON p.machine_id = m.id "
        "WHERE p.loop_num = ? ORDER BY m.code, p.evaluation_month", (number,))]


def insert(conn, data):
    keys = [k for k, v in data.items() if v is not None]
    cur = conn.execute(f"INSERT INTO capacity_parameters ({','.join(keys)}) VALUES ({','.join('?' for _ in keys)})",
                       tuple(data[k] for k in keys))
    return cur.lastrowid


def update(conn, parameter_id, data):
    sets = ", ".join(f"{k} = ?" for k in data)
    conn.execute(f"UPDATE capacity_parameters SET {sets} WHERE id = ?", tuple(data.values()) + (parameter_id,))


def set_pot(conn, parameter_id, pot_days, pot_total, stamp):
    conn.execute("UPDATE capacity_parameters SET pot_days = ?, pot_total = ?, updated_at = ? WHERE id = ?",
                 (pot_days, pot_total, stamp, parameter_id))


def refresh_pot(conn, machine_id, loop_num, month, pot_days, pot_total):
    conn.execute("UPDATE capacity_parameters SET pot_days = ?, pot_total = ? "
                 "WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ?",
                 (pot_days, pot_total, machine_id, loop_num, month))


def delete(conn, parameter_id):
    row = conn.execute("SELECT machine_id, loop_num, evaluation_month FROM capacity_parameters WHERE id = ?",
                       (parameter_id,)).fetchone()
    if not row:
        return
    conn.execute("DELETE FROM pot_days WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ?",
                 (row[0], row[1], row[2]))
    conn.execute("DELETE FROM capacity_parameters WHERE id = ?", (parameter_id,))


def stored_pot(conn, parameter_id):
    row = conn.execute("SELECT pot_days, pot_total, oee_without_setup, max_pull FROM capacity_parameters WHERE id = ?",
                       (parameter_id,)).fetchone()
    return dict(row) if row else {}


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM capacity_parameters").fetchone()[0]


def machine_map(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, machine_id FROM capacity_parameters")}


def last_configured(conn):
    return [dict(r) for r in conn.execute(
        "SELECT loop_num, evaluation_month, MAX(COALESCE(updated_at, created_at)) AS at FROM capacity_parameters "
        "GROUP BY loop_num, evaluation_month")]

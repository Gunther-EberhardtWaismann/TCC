from ..domain.device_tracker import with_machines


def load(conn, active_only=True):
    rows = [dict(r) for r in conn.execute("SELECT * FROM devices" + (" WHERE active = 1" if active_only else "")
                                          + " ORDER BY family, nominal_size, code")]
    fits = {}
    for device_id, machine_id in conn.execute("SELECT device_id, machine_id FROM device_machines"):
        fits.setdefault(device_id, set()).add(machine_id)
    return with_machines(rows, fits)


def family_of(conn, device_id):
    row = conn.execute("SELECT family FROM devices WHERE id = ?", (device_id,)).fetchone()
    return row[0] if row else None


def delete(conn, device_id):
    conn.execute("DELETE FROM device_machines WHERE device_id = ?", (device_id,))
    conn.execute("DELETE FROM devices WHERE id = ?", (device_id,))


def save(conn, device_id, values):
    if device_id:
        conn.execute("UPDATE devices SET code = ?, description = ?, family = ?, nominal_size = ?, quantity = ?, "
                     "active = ?, updated_at = ? WHERE id = ?", tuple(values) + (device_id,))
        return device_id
    return conn.execute("INSERT INTO devices (code, description, family, nominal_size, quantity, active, updated_at) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?)", tuple(values)).lastrowid


def set_machines(conn, device_id, machine_ids):
    conn.execute("DELETE FROM device_machines WHERE device_id = ?", (device_id,))
    conn.executemany("INSERT INTO device_machines (device_id, machine_id) VALUES (?, ?)",
                     [(device_id, m) for m in machine_ids])


def machines_by_size(conn):
    allowed = {}
    for mid, size in conn.execute("SELECT machine_id, nominal_size FROM machine_nominal_sizes"):
        allowed.setdefault(size, set()).add(mid)
    return allowed

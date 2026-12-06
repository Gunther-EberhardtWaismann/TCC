MACHINE_COLUMNS = ("id", "code", "description", "loop_num", "active", "plant_id", "oee_base")
MATERIAL_COLUMNS = ("material", "description", "cycle_time", "family", "machine_id", "disc_label")
DEMAND_COLUMNS = ("month", "material", "qty")
CYCLE_COLUMNS = ("material", "machine_id", "cycle_time")
BATCH = 5000


def version(conn, name):
    row = conn.execute("SELECT version FROM ref_state WHERE name = ?", (name,)).fetchone()
    return row[0] if row else None


def padded(rows, size):
    return [tuple(r)[:size] + (None,) * (size - len(tuple(r)[:size])) for r in rows]


def insert_all(conn, table, columns, rows):
    sql = f"INSERT OR REPLACE INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})"
    for start in range(0, len(rows), BATCH):
        conn.executemany(sql, rows[start:start + BATCH])


def demand_year(demand, year):
    year = str((demand or {}).get("year") or year).strip()
    return year if len(year) == 4 and year.isdigit() else ""


def demand_rows(demand, year):
    year = demand_year(demand, year)
    if not year:
        return []
    found = {}
    for row in (demand or {}).get("rows") or []:
        material = str(row[0] or "").strip().upper() if row else ""
        for month, value in enumerate(list(row[1:13]), start=1):
            try:
                qty = float(value or 0)
            except (TypeError, ValueError):
                qty = 0.0
            if material and qty > 0:
                found[(f"{year}-{month:02d}", material)] = qty
    return [(month, material, qty) for (month, material), qty in sorted(found.items())]


def replace_demand(conn, year, rows):
    if not year:
        return
    conn.execute("DELETE FROM ref_demand WHERE month BETWEEN ? AND ?", (f"{year}-01", f"{year}-12"))
    insert_all(conn, "ref_demand", DEMAND_COLUMNS, list(rows))


def cycle_rows(rows):
    found = {}
    for row in rows or []:
        try:
            material, machine_id, value = str(row[0] or "").strip().upper(), int(row[1]), float(row[2] or 0)
        except (TypeError, ValueError, IndexError):
            continue
        if material and value > 0:
            found[(material, machine_id)] = value
    return [(material, machine_id, value) for (material, machine_id), value in sorted(found.items())]


def replace(conn, name, stamp, machines, materials, now, demand=("", ()), cycles=()):
    conn.execute("DELETE FROM ref_machines")
    insert_all(conn, "ref_machines", MACHINE_COLUMNS, padded(machines, len(MACHINE_COLUMNS)))
    conn.execute("DELETE FROM ref_materials")
    insert_all(conn, "ref_materials", MATERIAL_COLUMNS, [tuple(r) for r in materials])
    conn.execute("DELETE FROM ref_cycle_times")
    insert_all(conn, "ref_cycle_times", CYCLE_COLUMNS, cycle_rows(cycles))
    replace_demand(conn, *demand)
    conn.execute("DELETE FROM ref_state WHERE name = ?", (name,))
    conn.execute("INSERT INTO ref_state (name, version, synced_at) VALUES (?, ?, ?)", (name, stamp, now))

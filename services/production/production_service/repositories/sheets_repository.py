import json

CHUNK = 500
ROW_COLUMNS = ("shift", "seq", "label", "slot_minutes", "stop_min", "setup_min", "tech_min", "org_min",
               "r_programmed", "r_setup", "r_technical", "r_tool", "r_organizational", "note")
HAS_DATA = ("(COALESCE(r.stop_min, 0) <> 0 OR COALESCE(r.setup_min, 0) <> 0 OR COALESCE(r.tech_min, 0) <> 0 "
            "OR COALESCE(r.org_min, 0) <> 0 OR COALESCE(r.note, '') <> '' "
            "OR EXISTS (SELECT 1 FROM oee_items i WHERE i.row_id = r.id))")


def staffing_of(text):
    try:
        staffing = json.loads(text or "{}")
    except ValueError:
        staffing = {}
    if not isinstance(staffing, dict):
        return {}
    for old in [k for k in staffing if k.endswith("_SUP")]:
        staffing.setdefault(old[:-3] + "PE", staffing.pop(old))
    return staffing


def find(conn, machine_id, work_date):
    row = conn.execute("SELECT * FROM oee_sheets WHERE machine_id = ? AND work_date = ?",
                       (machine_id, work_date)).fetchone()
    if not row:
        return None
    sheet = dict(row)
    sheet["staffing"] = staffing_of(row["staffing"])
    return sheet


def saved_rows(conn, sheet_ids):
    out = {}
    ids = list(sheet_ids)
    for start in range(0, len(ids), CHUNK):
        chunk = ids[start:start + CHUNK]
        marks = ",".join("?" * len(chunk))
        items = {}
        for it in conn.execute("SELECT i.* FROM oee_items i JOIN oee_rows r ON r.id = i.row_id "
                               f"WHERE r.sheet_id IN ({marks}) ORDER BY i.pos", chunk):
            items.setdefault(it["row_id"], []).append(dict(it))
        for r in conn.execute(f"SELECT * FROM oee_rows WHERE sheet_id IN ({marks}) ORDER BY shift, seq", chunk):
            row = dict(r)
            row["items"] = items.get(r["id"], [])
            out.setdefault(r["sheet_id"], []).append(row)
    return out


def rows_of(conn, sheet_id):
    return saved_rows(conn, [sheet_id]).get(sheet_id, [])


def clear_rows(conn, sheet_id):
    conn.execute("DELETE FROM oee_items WHERE row_id IN (SELECT id FROM oee_rows WHERE sheet_id = ?)", (sheet_id,))
    conn.execute("DELETE FROM oee_rows WHERE sheet_id = ?", (sheet_id,))


def save(conn, machine_id, work_date, meta, rows, now):
    staffing = json.dumps(meta["staffing"], ensure_ascii=False)
    header = (meta["process"], meta["notes"], staffing, now)
    existing = conn.execute("SELECT id FROM oee_sheets WHERE machine_id = ? AND work_date = ?",
                            (machine_id, work_date)).fetchone()
    if existing:
        sheet_id = existing["id"]
        conn.execute("UPDATE oee_sheets SET process=?, notes=?, staffing=?, updated_at=? WHERE id=?",
                     header + (sheet_id,))
        clear_rows(conn, sheet_id)
    else:
        sheet_id = conn.execute(
            "INSERT INTO oee_sheets (machine_id, work_date, process, notes, staffing, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)", (machine_id, work_date) + header).lastrowid
    insert_row = (f"INSERT INTO oee_rows (sheet_id, {', '.join(ROW_COLUMNS)}) "
                  f"VALUES (?, {', '.join('?' * len(ROW_COLUMNS))})")
    for r in rows:
        row_id = conn.execute(insert_row, (sheet_id,) + tuple(r[c] for c in ROW_COLUMNS)).lastrowid
        conn.executemany("INSERT INTO oee_items (row_id, pos, material, good, scrap) VALUES (?, ?, ?, ?, ?)",
                         [(row_id, i["pos"], i["material"], i["good"], i["scrap"]) for i in r["items"]])
    return sheet_id


def delete(conn, machine_id, work_date):
    sheet = conn.execute("SELECT id FROM oee_sheets WHERE machine_id = ? AND work_date = ?",
                         (machine_id, work_date)).fetchone()
    if not sheet:
        return False
    clear_rows(conn, sheet["id"])
    conn.execute("DELETE FROM oee_sheets WHERE id = ?", (sheet["id"],))
    return True


def month_ids(conn, machine_id, first, last):
    return {s["work_date"]: s["id"] for s in conn.execute(
        "SELECT id, work_date FROM oee_sheets WHERE machine_id = ? AND work_date BETWEEN ? AND ?",
        (machine_id, first, last))}


def dates_of_month(conn, machine_id, month):
    return [r["work_date"] for r in conn.execute(
        "SELECT work_date FROM oee_sheets WHERE machine_id = ? AND work_date LIKE ? ORDER BY work_date",
        (machine_id, month + "-%"))]


def between_with_codes(conn, first, last):
    return [dict(r) for r in conn.execute(
        "SELECT s.id, s.machine_id, s.work_date, s.process, m.code FROM oee_sheets s "
        "JOIN ref_machines m ON m.id = s.machine_id WHERE s.work_date BETWEEN ? AND ?", (first, last))]


def with_data_between(conn, first, last):
    return [tuple(r) for r in conn.execute(
        "SELECT s.id, s.machine_id, s.work_date, s.process, m.code FROM oee_sheets s "
        "JOIN ref_machines m ON m.id = s.machine_id WHERE s.work_date BETWEEN ? AND ? AND EXISTS "
        f"(SELECT 1 FROM oee_rows r WHERE r.sheet_id = s.id AND {HAS_DATA})", (first, last))]


def item_sums_between(conn, first, last):
    return [tuple(r) for r in conn.execute(
        "SELECT r.sheet_id, SUM(i.good), SUM(i.scrap) FROM oee_items i JOIN oee_rows r ON r.id = i.row_id "
        "JOIN oee_sheets s ON s.id = r.sheet_id WHERE s.work_date BETWEEN ? AND ? AND i.material <> '' "
        "GROUP BY r.sheet_id", (first, last))]


def months(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT substr(work_date, 1, 7) FROM oee_sheets") if r[0]]


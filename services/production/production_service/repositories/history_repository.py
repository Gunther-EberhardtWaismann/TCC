from ..readers.history_file import COLUMNS

BATCH = 5000


def facts_between(conn, first, last):
    return [tuple(r) for r in conn.execute(
        "SELECT mae, day, shift, slot, pn, good, nc, target, stop_min, setup_min, tech_min, org_min, r_programmed, "
        "r_technical, r_tool, r_organizational, pdcl, process FROM oee_history WHERE day BETWEEN ? AND ?",
        (first, last))]


def sums_between(conn, first, last):
    return [(r[0], str(r[1]), r[2] or "", r[3] or "", float(r[4] or 0), float(r[5] or 0)) for r in conn.execute(
        "SELECT day, mae, process, pdcl, SUM(good), SUM(nc) FROM oee_history WHERE day BETWEEN ? AND ? "
        "GROUP BY day, mae, process, pdcl", (first, last))]


def counts_by_machine(conn):
    return [tuple(r) for r in conn.execute("SELECT mae, process, pdcl, COUNT(*) FROM oee_history "
                                           "GROUP BY mae, process, pdcl")]


def months_with_data(conn):
    return [r[0] for r in conn.execute(
        "SELECT DISTINCT substr(day, 1, 7) FROM oee_history WHERE good > 0 OR setup_min > 0") if r[0]]


def replace_month(conn, month, rows, file_name, machines, now):
    insert = f"INSERT INTO oee_history ({','.join(COLUMNS)}) VALUES ({','.join('?' * len(COLUMNS))})"
    conn.execute("DELETE FROM oee_history WHERE day BETWEEN ? AND ?", (month + "-01", month + "-31"))
    for start in range(0, len(rows), BATCH):
        conn.executemany(insert, rows[start:start + BATCH])
    conn.execute("DELETE FROM oee_history_imports WHERE month = ?", (month,))
    conn.execute("INSERT INTO oee_history_imports (month, file_name, rows, machines, imported_at) "
                 "VALUES (?, ?, ?, ?, ?)", (month, file_name or "", len(rows), machines, now))


def month_loads(conn):
    loads = {r["month"]: dict(r) for r in conn.execute("SELECT * FROM oee_history_imports")}
    out = []
    for month, rows, machines in conn.execute("SELECT substr(day, 1, 7), COUNT(*), COUNT(DISTINCT mae) "
                                              "FROM oee_history GROUP BY substr(day, 1, 7)"):
        load = loads.get(month) or {}
        out.append({"month": month, "rows": rows, "machines": machines, "file_name": load.get("file_name") or "",
                    "imported_at": load.get("imported_at") or ""})
    return sorted(out, key=lambda m: m["month"], reverse=True)


def part_totals(conn):
    return [(r[0], r[1], r[2]) for r in conn.execute(
        "SELECT mae, pn, SUM(good) AS g FROM oee_history WHERE pn <> '' GROUP BY mae, pn")]


def machine_lines(conn):
    return [(r[0], r[1], r[2]) for r in conn.execute(
        "SELECT mae, MAX(pdcl) AS p, MAX(process) AS x FROM oee_history WHERE pdcl <> '' OR process <> '' GROUP BY mae")]


def daily(conn, mae, until, limit):
    return [{"day": r["day"], "g": r["g"], "t": r["t"], "s": r["s"]} for r in conn.execute(
        "SELECT day, SUM(CASE WHEN target > 0 THEN good END) g, SUM(target) t, SUM(setup_min) s FROM oee_history "
        "WHERE mae = ? AND day <= ? GROUP BY day HAVING t > 0 ORDER BY day DESC LIMIT ?", (str(mae), until, limit))]


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM oee_history").fetchone()[0]

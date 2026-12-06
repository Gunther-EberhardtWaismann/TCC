def pot_days(conn, machine_id, loop_num, month):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM pot_days WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ? ORDER BY date",
        (machine_id, loop_num, month))]


def producing_days(conn, machine_id, loop_num, month):
    row = conn.execute("SELECT COUNT(*) AS days, SUM(pot_minutes) AS minutes FROM pot_days "
                       "WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ? AND produce = 1",
                       (machine_id, loop_num, month)).fetchone()
    return (row[0], row[1] or 0) if row and row[0] else None


def holidays(conn, year):
    return [dict(r) for r in conn.execute("SELECT * FROM holidays WHERE date LIKE ? ORDER BY date", (f"{year}-%",))]


def insert_holiday(conn, day, description, kind="National"):
    conn.execute("INSERT OR IGNORE INTO holidays (date, description, type) VALUES (?, ?, ?)", (day, description, kind))


def insert_days(conn, machine_id, loop_num, month, rows):
    conn.executemany("INSERT OR IGNORE INTO pot_days (machine_id, loop_num, evaluation_month, date, weekday, produce, "
                     "pot_minutes) VALUES (?, ?, ?, ?, ?, ?, ?)",
                     [(machine_id, loop_num, month, day, weekday, produce, minutes)
                      for day, weekday, produce, minutes in rows])


def save_day(conn, machine_id, loop_num, month, day, weekday, produce, minutes):
    found = conn.execute("SELECT id FROM pot_days WHERE machine_id = ? AND loop_num = ? AND evaluation_month = ? "
                         "AND date = ?", (machine_id, loop_num, month, day)).fetchone()
    if found:
        conn.execute("UPDATE pot_days SET weekday = ?, produce = ?, pot_minutes = ? WHERE id = ?",
                     (weekday, produce, minutes, found[0]))
    else:
        conn.execute("INSERT INTO pot_days (machine_id, loop_num, evaluation_month, date, weekday, produce, pot_minutes) "
                     "VALUES (?, ?, ?, ?, ?, ?, ?)", (machine_id, loop_num, month, day, weekday, produce, minutes))

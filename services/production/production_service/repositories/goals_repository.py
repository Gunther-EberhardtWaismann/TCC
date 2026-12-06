def between(conn, first, last):
    return [(r[0], r[1], r[2]) for r in conn.execute(
        "SELECT process, day, pieces FROM process_goals WHERE day BETWEEN ? AND ?", (first, last))]


def stored_names(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT process FROM process_goals")]


def stored_years(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT substr(day, 1, 4) FROM process_goals")]


def delete_days(conn, names, days):
    conn.execute("DELETE FROM process_goals WHERE process IN (%s) AND day IN (%s)"
                 % (",".join("?" * len(names)), ",".join("?" * len(days))), list(names) + list(days))


def insert(conn, rows):
    conn.executemany("INSERT INTO process_goals (process, day, pieces) VALUES (?, ?, ?)", rows)


def upsert(conn, rows):
    conn.executemany("INSERT OR REPLACE INTO process_goals (process, day, pieces) VALUES (?, ?, ?)", rows)


def delete_pairs(conn, pairs):
    if pairs:
        conn.executemany("DELETE FROM process_goals WHERE process = ? AND day = ?", pairs)


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM process_goals").fetchone()[0]

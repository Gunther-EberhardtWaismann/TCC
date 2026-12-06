def replace(conn, rows):
    conn.execute("DELETE FROM stock_limits")
    conn.executemany("INSERT OR REPLACE INTO stock_limits (material, min_qty, max_qty, safety_qty) VALUES (?, ?, ?, ?)",
                     rows)


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM stock_limits").fetchone()[0]


def all_limits(conn):
    return {r[0]: (r[1], r[2], r[3]) for r in conn.execute(
        "SELECT material, min_qty, max_qty, safety_qty FROM stock_limits")}

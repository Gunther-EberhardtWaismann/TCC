def links(conn):
    return {str(m).strip(): (p or "", d or "")
            for m, p, d in conn.execute("SELECT mae, process, pdcl FROM machine_processes")}


def replace(conn, mae, link, now):
    conn.execute("DELETE FROM machine_processes WHERE mae = ?", (mae,))
    if link:
        conn.execute("INSERT INTO machine_processes (mae, process, pdcl, updated_at) VALUES (?, ?, ?, ?)",
                     (mae, link[0], link[1], now))

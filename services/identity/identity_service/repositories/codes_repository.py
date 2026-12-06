def record(conn, codes, today):
    conn.executemany("INSERT INTO directory_codes_seen (code, seen_on) VALUES (?, ?) "
                     "ON CONFLICT (code) DO UPDATE SET seen_on = excluded.seen_on", [(code, today) for code in codes])


def all_rows(conn):
    return [dict(r) for r in conn.execute("SELECT code, seen_on FROM directory_codes_seen ORDER BY seen_on DESC, code")]

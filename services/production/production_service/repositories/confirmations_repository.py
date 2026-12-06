CHUNK = 500


def between(conn, first, last):
    return [dict(r) for r in conn.execute("SELECT * FROM sap_confirmations WHERE day BETWEEN ? AND ?", (first, last))]


def months(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT substr(day, 1, 7) FROM sap_confirmations") if r[0]]


def replace_days(conn, days, codes, rows):
    marks = ",".join("?" * len(codes)) if codes else ""
    for i in range(0, len(days), CHUNK):
        chunk = days[i:i + CHUNK]
        if codes is None:
            conn.execute(f"DELETE FROM sap_confirmations WHERE day IN ({','.join('?' * len(chunk))})", chunk)
        elif codes:
            conn.execute(f"DELETE FROM sap_confirmations WHERE day IN ({','.join('?' * len(chunk))}) "
                         f"AND CAST(mae AS TEXT) IN ({marks})", chunk + sorted(codes))
    conn.executemany("INSERT INTO sap_confirmations (mae, day, pn, qty, pdcl, process) VALUES (?, ?, ?, ?, ?, ?)", rows)


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM sap_confirmations").fetchone()[0]

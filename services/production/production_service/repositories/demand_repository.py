def between(conn, first, last):
    return [(r[0], r[1], float(r[2] or 0)) for r in conn.execute(
        "SELECT material, month, qty FROM ref_demand WHERE month BETWEEN ? AND ? AND qty > 0 ORDER BY month, material",
        (first, last))]

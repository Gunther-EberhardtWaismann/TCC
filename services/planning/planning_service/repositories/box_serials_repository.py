def reserve(conn, year, count):
    name = str(year)
    if not conn.execute("UPDATE production_box_serials SET last_number = last_number + ? WHERE name = ?",
                        (count, name)).rowcount:
        conn.execute("INSERT INTO production_box_serials (name, last_number) VALUES (?, ?)", (name, count))
    last = int(conn.execute("SELECT last_number FROM production_box_serials WHERE name = ?", (name,)).fetchone()[0])
    return range(last - count + 1, last + 1)

import sqlite3

from .batches import chunks, marks

LOOP_ROWS = """
    SELECT n.number, COALESCE(l.description, '') AS description, COALESCE(l.owner, '') AS owner,
           COALESCE(l.family, '') AS family,
           (SELECT MIN(code) FROM machines WHERE loop_num = n.number AND active = 1) AS machine
    FROM (SELECT number FROM loops UNION SELECT DISTINCT loop_num FROM materials WHERE loop_num > 0) n
    LEFT JOIN loops l ON l.number = n.number WHERE n.number > 0 ORDER BY n.number"""


def months_with_demand(conn, months):
    return [m for m in months
            if conn.execute(f"SELECT 1 FROM materials WHERE loop_num > 0 AND demand_{m} > 0 LIMIT 1").fetchone()]


def loops(conn):
    return [dict(r) for r in conn.execute(LOOP_ROWS)]


def setup_table(conn):
    table = {}
    try:
        for code, a, b, minutes in conn.execute(
                "SELECT m.code, t.from_size, t.to_size, t.minutes FROM machine_setup_times t "
                "JOIN machines m ON m.id = t.machine_id"):
            table.setdefault(code, {})["%s>%s" % (a, b)] = minutes
    except sqlite3.Error:
        return {}
    return table


def loop_links(conn, codes):
    loop_of, machine_of = {}, {}
    try:
        for block in chunks(codes):
            for material, loop, machine in conn.execute(
                    "SELECT m.material, m.loop_num, COALESCE(maq.code, '') FROM materials m "
                    "LEFT JOIN machines maq ON maq.id = m.machine_id "
                    f"WHERE m.loop_num > 0 AND m.material IN ({marks(block)})", block):
                loop_of[material], machine_of[material] = loop, machine
    except sqlite3.Error:
        return {}, {}
    return loop_of, machine_of


def nominal_sizes(conn, materials):
    sizes = {}
    codes = [m for m in set(materials) if m]
    try:
        for block in chunks(codes):
            for material, size in conn.execute(
                    f"SELECT material, nominal_size FROM material_nominal_size WHERE material IN ({marks(block)})", block):
                if size:
                    sizes[material] = size
    except sqlite3.Error:
        return sizes
    return sizes


def material_rows(conn, materials):
    rows = []
    for block in chunks([m for m in set(materials) if m]):
        rows += [dict(r) for r in conn.execute(
            f"SELECT material, family, description FROM materials WHERE material IN ({marks(block)})", block)]
    return rows

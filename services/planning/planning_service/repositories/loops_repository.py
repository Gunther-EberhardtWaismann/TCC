import sqlite3
from types import MappingProxyType

LOOP_SCOPE = MappingProxyType({"plant": "l.plant_id", "loop": "l.number", "family": "l.family",
                               "loop_number": "l.number"})


def all_loops(conn, scope=("", [])):
    return [dict(r) for r in conn.execute(f"SELECT * FROM loops l WHERE 1=1{scope[0]} ORDER BY number", scope[1])]


def by_number(conn, number):
    row = conn.execute("SELECT * FROM loops WHERE number = ?", (number,)).fetchone()
    return dict(row) if row else None


def by_id(conn, loop_id):
    row = conn.execute("SELECT * FROM loops WHERE id = ?", (loop_id,)).fetchone()
    return dict(row) if row else None


def number_descriptions(conn):
    try:
        return [(r[0], r[1]) for r in conn.execute("SELECT number, description FROM loops")]
    except sqlite3.Error:
        return []


def family_by_number(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT number, family FROM loops")}


def family_by_id(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, family FROM loops")}


def numbers(conn):
    return [r[0] for r in conn.execute("SELECT number FROM loops ORDER BY number")]


def insert(conn, values, plant_id, stamp):
    conn.execute("INSERT INTO loops (number, description, owner, family, mrp_controller, plant_id, created_at) "
                 "VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (values["number"], values["description"], values["owner"], values["family"],
                  values["mrp_controller"], plant_id, stamp))


def update(conn, loop_id, values):
    conn.execute("UPDATE loops SET number = ?, description = ?, owner = ?, family = ?, mrp_controller = ? WHERE id = ?",
                 (values["number"], values["description"], values["owner"], values["family"],
                  values["mrp_controller"], loop_id))


def delete(conn, loop_id):
    conn.execute("DELETE FROM loops WHERE id = ?", (loop_id,))


def number_taken(conn, number, loop_id=None):
    row = conn.execute("SELECT id FROM loops WHERE number = ?", (number,)).fetchone()
    return bool(row) and row[0] != loop_id


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM loops").fetchone()[0]


def controllers(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT family, mrp_controller FROM loops")]


def with_counts(conn, scope=("", [])):
    return [dict(r) for r in conn.execute(
        "SELECT l.*, (SELECT COUNT(*) FROM machines m WHERE m.loop_num = l.number AND m.active = 1) AS machine_count, "
        "(SELECT COUNT(*) FROM materials t WHERE t.loop_num = l.number) AS material_count "
        f"FROM loops l WHERE 1=1{scope[0]} ORDER BY l.number", scope[1])]


def api_rows(conn):
    return [dict(r) for r in conn.execute("SELECT id, number, description, owner FROM loops ORDER BY number")]


def controller_by_number(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT number, mrp_controller FROM loops")}


def number_by_id(conn):
    return {r[0]: r[1] for r in conn.execute("SELECT id, number FROM loops")}

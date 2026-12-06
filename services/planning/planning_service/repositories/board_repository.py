import sqlite3


def layout(conn, family, month):
    try:
        row = conn.execute("SELECT layout FROM family_board WHERE family = ? AND month = ?", (family, month)).fetchone()
    except sqlite3.Error:
        return None
    return row[0] if row else None


def save(conn, family, month, text, stamp):
    conn.execute("INSERT OR REPLACE INTO family_board (family, month, layout, updated_at) VALUES (?, ?, ?, ?)",
                 (family, month, text, stamp))


def reset(conn, family, month):
    conn.execute("DELETE FROM family_board WHERE family = ? AND month = ?", (family, month))


def first_machine(conn, loop):
    row = conn.execute("SELECT id, code FROM machines WHERE loop_num = ? AND active = 1 ORDER BY code LIMIT 1",
                       (int(loop),)).fetchone()
    return (row[0], row[1]) if row else None

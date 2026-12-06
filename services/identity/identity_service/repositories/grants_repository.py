import json

SUBJECT_TABLES = ("plant_links", "screen_grants", "filter_grants")


def counts(conn):
    return {
        "screen_grants": conn.execute("SELECT COUNT(*) FROM screen_grants").fetchone()[0],
        "filter_grants": conn.execute("SELECT COUNT(*) FROM filter_grants").fetchone()[0],
    }


def forget_subject(conn, subject):
    for table in SUBJECT_TABLES:
        conn.execute(f"DELETE FROM {table} WHERE subject = ?", (subject,))


def replace_plant_links(conn, subject, plant_ids):
    conn.execute("DELETE FROM plant_links WHERE subject = ?", (subject,))
    for pid in sorted(plant_ids):
        conn.execute("INSERT OR IGNORE INTO plant_links (plant_id, subject) VALUES (?, ?)", (pid, subject))


def set_screen_level(conn, screen, subject, level):
    conn.execute("INSERT OR REPLACE INTO screen_grants (screen, subject, level) VALUES (?, ?, ?)", (screen, subject, level))


def clear_screen_level(conn, screen, subject):
    conn.execute("DELETE FROM screen_grants WHERE screen = ? AND subject = ?", (screen, subject))


def filter_rows(conn):
    rows = []
    for r in conn.execute("SELECT * FROM filter_grants ORDER BY field, screen, subject"):
        item = dict(r)
        try:
            item["values"] = json.loads(item["allowed"] or "[]")
        except ValueError:
            item["values"] = []
        rows.append(item)
    return rows


def delete_filter(conn, grant_id):
    conn.execute("DELETE FROM filter_grants WHERE id = ?", (grant_id,))


def save_filter(conn, field, screen, subject, values, visible):
    conn.execute("INSERT OR REPLACE INTO filter_grants (field, screen, subject, allowed, visible) VALUES (?, ?, ?, ?, ?)",
                 (field, screen, subject, json.dumps(values, ensure_ascii=False), 1 if visible else 0))


def reset_imports(conn):
    conn.execute("DELETE FROM import_grants")


def save_import(conn, kind, group_ids):
    conn.execute("INSERT OR REPLACE INTO import_grants (kind, group_ids) VALUES (?, ?)",
                 (kind, ",".join(str(i) for i in group_ids)))

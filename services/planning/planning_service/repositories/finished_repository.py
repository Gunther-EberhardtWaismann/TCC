import sqlite3

from ..domain import finished_rule
from . import settings_repository


def rule(conn):
    try:
        return finished_rule.from_settings(settings_repository.values(conn, finished_rule.KEYS))
    except sqlite3.Error:
        return finished_rule.DEFAULT


def saved(conn):
    try:
        return bool(settings_repository.values(conn, finished_rule.KEYS))
    except sqlite3.Error:
        return False


def save(conn, values):
    for key in finished_rule.KEYS:
        settings_repository.put(conn, key, values.get(key, ""))


def known_materials(conn):
    found = {}
    for material, description in conn.execute("SELECT material, description FROM materials"):
        code = str(material or "").strip()
        if code:
            found[code] = [description or "", ""]
    for material, text in conn.execute("SELECT material, MAX(short_text) FROM requirements "
                                       "WHERE material IS NOT NULL AND material <> '' GROUP BY material"):
        code = str(material or "").strip()
        if code:
            found.setdefault(code, ["", ""])[1] = text or ""
    return [(code, descriptions[0], descriptions[1]) for code, descriptions in sorted(found.items())]


def description_of(conn, code):
    row = conn.execute("SELECT description FROM materials WHERE material = ?", (code,)).fetchone()
    text = conn.execute("SELECT MAX(short_text) FROM requirements WHERE material = ?", (code,)).fetchone()
    return (row[0] if row and row[0] else ""), (text[0] if text and text[0] else "")

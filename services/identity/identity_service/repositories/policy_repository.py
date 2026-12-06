import json
import sqlite3


def groups(conn):
    return {r["id"]: dict(r) for r in conn.execute("SELECT * FROM app_groups")}


def plants(conn):
    return {r["id"]: dict(r) for r in conn.execute("SELECT * FROM plants ORDER BY code")}


def plant_links(conn):
    out = {}
    for r in conn.execute("SELECT plant_id, subject FROM plant_links"):
        out.setdefault(r["subject"], []).append(r["plant_id"])
    return out


def screens(conn, levels):
    out = {}
    for r in conn.execute("SELECT screen, subject, level FROM screen_grants"):
        if r["level"] in levels:
            out.setdefault(r["subject"], {})[r["screen"]] = r["level"]
    return out


def filters(conn):
    out = []
    for r in conn.execute("SELECT field, screen, subject, allowed, visible FROM filter_grants"):
        try:
            values = [str(v) for v in json.loads(r["allowed"] or "[]")]
        except ValueError:
            values = []
        out.append({"field": r["field"], "screen": r["screen"] or "", "subject": r["subject"],
                    "allowed": values or None, "visible": bool(r["visible"])})
    return out


def imports(conn):
    try:
        rows = conn.execute("SELECT kind, group_ids FROM import_grants").fetchall()
    except sqlite3.Error:
        return {}
    return {r["kind"]: [int(x) for x in (r["group_ids"] or "").split(",") if x.strip().isdigit()] for r in rows}


def settings(conn):
    return {r["key"][6:]: r["value"] for r in conn.execute("SELECT key, value FROM app_settings WHERE key LIKE 'admin.%'")}


def departments(conn):
    return {r["id"]: dict(r) for r in conn.execute("SELECT * FROM departments ORDER BY code")}


def families(conn):
    return {r["code"]: dict(r) for r in conn.execute("SELECT * FROM families ORDER BY sort_order, name")}


def controllers(conn):
    return {r["code"]: r["department_id"] for r in conn.execute("SELECT code, department_id FROM mrp_controllers")}

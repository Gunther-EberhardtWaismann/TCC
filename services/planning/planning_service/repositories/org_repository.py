from types import MappingProxyType

FAMILY_COLUMNS = MappingProxyType({"materials": ("materials", "family"), "loops": ("loops", "family"),
                                   "devices": ("devices", "family"), "npk": ("npk_rules", "family"),
                                   "needs": ("needs_families", "material_family")})
CONTROLLER_TABLES = MappingProxyType({"materials": "materials", "loops": "loops", "md04": "requirements"})


def machines(conn):
    return [dict(r) for r in conn.execute(
        "SELECT id, code, description, active, loop_num, department_id FROM machines ORDER BY code")]


def loops(conn):
    return [dict(r) for r in conn.execute(
        "SELECT number, description, family, mrp_controller FROM loops ORDER BY number")]


def grouped(conn, table, column):
    return {str(r[0]): r[1] for r in conn.execute(
        f"SELECT UPPER(TRIM({column})), COUNT(*) FROM {table} WHERE COALESCE(TRIM({column}), '') != '' "
        f"GROUP BY UPPER(TRIM({column}))")}


def family_usage(conn):
    usage = {}
    for kind, (table, column) in FAMILY_COLUMNS.items():
        for code, n in grouped(conn, table, column).items():
            usage.setdefault(code, {})[kind] = n
    return usage


def split_counts(found):
    out = {}
    for code, n in found.items():
        for part in str(code).replace(";", ",").split(","):
            if part.strip():
                out[part.strip()] = out.get(part.strip(), 0) + n
    return out


def controllers(conn):
    found = {}
    for kind, table in CONTROLLER_TABLES.items():
        for code, n in split_counts(grouped(conn, table, "mrp_controller")).items():
            found.setdefault(code, {})[kind] = n
    return found


def controller_totals(conn):
    return {code: sum(counts.values()) for code, counts in controllers(conn).items()}

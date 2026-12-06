import sqlite3

from .batches import chunks, marks, sorted_blocks

DESCRIPTION_SOURCES = (
    "SELECT material, MAX(description) FROM material_routings WHERE description != '' GROUP BY material",
    "SELECT material, MAX(short_text) FROM requirements WHERE short_text != '' GROUP BY material",
    "SELECT material, description FROM material_descriptions WHERE description != ''",
    "SELECT material, description FROM materials WHERE description != ''",
)
DESCRIPTION_SOURCES_OF = (
    "SELECT material, MAX(description) FROM material_routings WHERE description != '' AND material IN (%s) "
    "GROUP BY material",
    "SELECT material, MAX(short_text) FROM requirements WHERE short_text != '' AND material IN (%s) GROUP BY material",
    "SELECT material, description FROM material_descriptions WHERE description != '' AND material IN (%s)",
    "SELECT material, description FROM materials WHERE description != '' AND material IN (%s)",
)
DESCRIPTION_SEARCH = ("SELECT DISTINCT material FROM material_routings WHERE UPPER(description) LIKE ?",
                      "SELECT DISTINCT material FROM requirements WHERE UPPER(short_text) LIKE ?",
                      "SELECT material FROM material_descriptions WHERE UPPER(description) LIKE ?",
                      "SELECT material FROM materials WHERE UPPER(description) LIKE ?")


def relations(conn, components=None, parents=None):
    where, params = "", []
    if components is not None:
        params = list(components)
        where = " WHERE component IN (%s)" % marks(params)
    elif parents is not None:
        params = list(parents)
        where = " WHERE parent_material IN (%s)" % marks(params)
    cursor = conn.execute(f"""
        SELECT parent_material, component, MIN(CAST(group_counter AS INTEGER)) AS alt,
               quantity, unit, COUNT(*) AS lines, MIN(operation_no) AS operation_no,
               MIN(work_center) AS work_center
        FROM bom_links{where} GROUP BY parent_material, component
        ORDER BY parent_material, component""", params)
    names = [d[0] for d in cursor.description]
    return [dict(zip(names, row)) for row in cursor]


def link_pairs(conn):
    try:
        return [tuple(r) for r in conn.execute("SELECT DISTINCT parent_material, component FROM bom_links "
                                               "ORDER BY parent_material, component")]
    except sqlite3.OperationalError:
        return []


def has_links(conn):
    try:
        return conn.execute("SELECT COUNT(*) FROM bom_links").fetchone()[0] > 0
    except sqlite3.OperationalError:
        return False


def dependent_rows(conn):
    try:
        return conn.execute("SELECT DISTINCT material, mrp_element_data FROM requirements "
                            "WHERE mrp_element IN ('ResOrd', 'NecDep') AND mrp_element_data LIKE '%/%'").fetchall()
    except sqlite3.Error:
        return []


def descriptions(conn):
    result = {}
    for sql in DESCRIPTION_SOURCES:
        try:
            for code, text in conn.execute(sql):
                if text:
                    result[code] = " ".join(str(text).split())
        except sqlite3.OperationalError:
            continue
    return result


def descriptions_of(conn, codes):
    result = {}
    for sql in DESCRIPTION_SOURCES_OF:
        for block in sorted_blocks(codes):
            try:
                for code, text in conn.execute(sql % marks(block), block):
                    if text:
                        result[code] = " ".join(str(text).split())
            except sqlite3.OperationalError:
                break
    return result


def master_descriptions(conn, codes):
    found = {}
    for block in chunks(codes):
        for table in ("material_descriptions", "materials"):
            try:
                for code, text in conn.execute(
                        f"SELECT material, description FROM {table} WHERE material IN ({marks(block)})", block):
                    if text and not found.get(code):
                        found[code] = text
            except sqlite3.Error:
                continue
    return found


def in_bom(conn, codes):
    found = set()
    for block in sorted_blocks(codes):
        for sql in (f"SELECT DISTINCT parent_material FROM bom_links WHERE parent_material IN ({marks(block)})",
                    f"SELECT DISTINCT component FROM bom_links WHERE component IN ({marks(block)})"):
            found.update(r[0] for r in conn.execute(sql, block))
    return found


def codes_like(conn, like):
    found = set()
    for sql in ("SELECT DISTINCT parent_material FROM bom_links WHERE UPPER(parent_material) LIKE ?",
                "SELECT DISTINCT component FROM bom_links WHERE UPPER(component) LIKE ?"):
        found.update(r[0] for r in conn.execute(sql, (like,)))
    return found


def described_like(conn, like):
    found = set()
    for sql in DESCRIPTION_SEARCH:
        try:
            found.update(r[0] for r in conn.execute(sql, (like,)))
        except sqlite3.OperationalError:
            continue
    return found


def master_description(conn, code):
    try:
        row = conn.execute("SELECT description FROM material_descriptions WHERE material = ?", (code,)).fetchone()
    except sqlite3.Error:
        return ""
    return (row[0] if row else "") or ""

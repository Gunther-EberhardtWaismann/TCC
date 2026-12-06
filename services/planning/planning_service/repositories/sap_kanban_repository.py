import sqlite3
from collections import Counter, defaultdict

from .batches import chunks, marks, sorted_blocks


def cycles(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM sap_pkhd WHERE matnr != '' ORDER BY matnr, pknum")]


def container_counts(conn):
    containers = defaultdict(Counter)
    for pknum, status, count in conn.execute("SELECT pknum, pkbst, COUNT(*) AS n FROM sap_pkps GROUP BY pknum, pkbst"):
        containers[pknum][status] = count
    return containers


def counts(conn):
    return {"pkhd": conn.execute("SELECT COUNT(*) FROM sap_pkhd").fetchone()[0],
            "pkps": conn.execute("SELECT COUNT(*) FROM sap_pkps").fetchone()[0]}


def family_materials(conn, family_names):
    names = sorted(family_names)
    if not names:
        return set()
    return {r[0] for r in conn.execute(f"SELECT material FROM materials WHERE family IN ({marks(names)})", names)}


def replace_pkhd(conn, columns, rows, allowed):
    if allowed is None:
        conn.execute("DELETE FROM sap_pkhd")
    else:
        for block in chunks(sorted(allowed)):
            conn.execute(f"DELETE FROM sap_pkhd WHERE matnr IN ({marks(block)})", block)
    conn.executemany(f"INSERT OR REPLACE INTO sap_pkhd ({','.join(columns)}) VALUES ({marks(columns)})", rows)


def cycle_owners(conn):
    return [(r[0], r[1]) for r in conn.execute("SELECT pknum, matnr FROM sap_pkhd")]


def replace_pkps(conn, columns, rows, mine):
    if mine is None:
        conn.execute("DELETE FROM sap_pkps")
    else:
        for block in chunks(sorted(mine)):
            conn.execute(f"DELETE FROM sap_pkps WHERE pknum IN ({marks(block)})", block)
    conn.executemany(f"INSERT OR REPLACE INTO sap_pkps ({','.join(columns)}) VALUES ({marks(columns)})", rows)


def loop_numbers(conn):
    return [r[0] for r in conn.execute("SELECT DISTINCT loop_num FROM materials WHERE loop_num > 0 ORDER BY loop_num")]


def family_names(conn):
    return sorted({r[0] for r in conn.execute(
        "SELECT DISTINCT family FROM materials WHERE loop_num > 0 AND COALESCE(family, '') != ''")})


def supply_areas(conn):
    try:
        return [r[0] for r in conn.execute(
            "SELECT DISTINCT prvbe FROM sap_pkhd WHERE COALESCE(prvbe, '') != '' ORDER BY prvbe")]
    except sqlite3.Error:
        return []


def family_loops(conn, family):
    return {r[0] for r in conn.execute(
        "SELECT DISTINCT m.loop_num FROM materials m LEFT JOIN loops l ON l.number = m.loop_num WHERE m.loop_num > 0 "
        "AND (UPPER(COALESCE(m.family, '')) = ? OR UPPER(COALESCE(l.family, '')) = ?)", (family.upper(), family.upper()))}


def text_loops(conn, like):
    hits = {r[0] for r in conn.execute(
        "SELECT DISTINCT loop_num FROM materials WHERE loop_num > 0 AND (UPPER(material) LIKE ? OR "
        "UPPER(COALESCE(description, '')) LIKE ?)", (like, like))}
    try:
        hits |= {r[0] for r in conn.execute(
            "SELECT DISTINCT m.loop_num FROM sap_pkhd p JOIN materials m ON m.material = p.matnr "
            "WHERE m.loop_num > 0 AND UPPER(p.pknum) LIKE ?", (like,))}
    except sqlite3.Error:
        pass
    return hits


def material_info(conn):
    return {r[0]: (r[1] or "", r[2]) for r in conn.execute("SELECT material, description, family FROM materials")}


def routed(conn, materials):
    found = set()
    for block in sorted_blocks(materials):
        found.update(r[0] for r in conn.execute(
            f"SELECT DISTINCT material FROM material_routings WHERE material IN ({marks(block)})", block))
    return found


ROUTED_DESCRIPTIONS = (
    "SELECT material, MAX(description) FROM material_routings WHERE description != '' AND material IN (%s) "
    "GROUP BY material",
    "SELECT material, description FROM material_descriptions WHERE description != '' AND material IN (%s)",
    "SELECT material, description FROM materials WHERE description != '' AND material IN (%s)")


def descriptions(conn, materials):
    result = {}
    for sql in ROUTED_DESCRIPTIONS:
        for block in sorted_blocks(materials):
            try:
                for code, text in conn.execute(sql % marks(block), block):
                    if text:
                        result[code] = " ".join(str(text).split())
            except sqlite3.Error:
                break
    return result

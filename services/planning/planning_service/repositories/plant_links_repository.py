from types import MappingProxyType

KINDS = MappingProxyType({
    "materials": ("SELECT id, material AS code, description, family, plant_id FROM materials", "material",
                  "description", "family", "plant_id"),
    "machines": ("SELECT m.id, m.code, m.description, l.family, m.plant_id FROM machines m "
                 "LEFT JOIN loops l ON l.number = m.loop_num", "m.code", "m.description", "l.family", "m.plant_id"),
    "loops": ("SELECT id, CAST(number AS TEXT) AS code, description, family, plant_id FROM loops",
              "CAST(number AS TEXT)", "description", "family", "plant_id"),
})
TABLES = ("materials", "machines", "loops")
CHUNK = 500


def filtered(kind, text, family, plant, default_plant):
    base, code_col, text_col, family_col, plant_col = KINDS[kind]
    where, args = [], []
    if text:
        where.append(f"(UPPER({code_col}) LIKE ? OR UPPER(COALESCE({text_col}, '')) LIKE ?)")
        args += [f"%{text}%", f"%{text}%"]
    if family:
        where.append(f"{family_col} = ?")
        args.append(family)
    if plant:
        where.append(f"COALESCE({plant_col}, ?) = ?")
        args += [default_plant or 0, plant]
    return base + ((" WHERE " + " AND ".join(where)) if where else ""), args


def rows(conn, kind, text, family, plant, default_plant, limit):
    sql, args = filtered(kind, text, family, plant, default_plant)
    total = conn.execute(f"SELECT COUNT(*) FROM ({sql}) AS found", args).fetchone()[0]
    found = [dict(r) for r in conn.execute(sql + " ORDER BY 2 LIMIT ?", args + [limit])]
    return found, total


def ids(conn, kind, text, family, plant, default_plant):
    sql, args = filtered(kind, text, family, plant, default_plant)
    return [r[0] for r in conn.execute(sql, args)]


def assign(conn, kind, ids_, plant_id, options):
    for start in range(0, len(ids_), CHUNK):
        block = ids_[start:start + CHUNK]
        marks = ",".join("?" * len(block))
        conn.execute(f"UPDATE {kind} SET plant_id = ? WHERE id IN ({marks})", [plant_id] + block)
        if kind == "machines" and options.get("with_materials"):
            conn.execute(f"UPDATE materials SET plant_id = ? WHERE machine_id IN ({marks})", [plant_id] + block)
    return len(ids_)


def usage(conn, default_plant):
    effective, explicit = {}, {}
    for table in TABLES:
        effective[table] = {r[0]: r[1] for r in conn.execute(
            f"SELECT COALESCE(plant_id, ?) AS p, COUNT(*) FROM {table} GROUP BY COALESCE(plant_id, ?)",
            (default_plant or 0, default_plant or 0))}
        explicit[table] = {r[0]: r[1] for r in conn.execute(
            f"SELECT plant_id, COUNT(*) FROM {table} WHERE plant_id IS NOT NULL GROUP BY plant_id")}
    return effective, explicit

FIELD_COLUMNS = (("pdcl", "pdcl"), ("process", "process"), ("machine", "mae"))


def row_filter(actor, path):
    if actor.user.admin:
        return None
    rules = [(column, allowed) for field, column in FIELD_COLUMNS
             for allowed in [actor.field_rule(field, path)[0]] if allowed is not None]
    if not rules:
        return None
    return lambda row: all(str(row[column] or "").strip().upper() in allowed for column, allowed in rules)


def only(rows, ok):
    return rows if ok is None else [r for r in rows if ok(r)]

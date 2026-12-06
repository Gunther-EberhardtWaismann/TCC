from types import MappingProxyType

from relowisa_shared import families

from . import disc_series

SUBCATEGORIES = MappingProxyType({"DISCS": disc_series.SERIES})
ALL_SUBCATEGORIES = tuple(sorted({s for subs in SUBCATEGORIES.values() for s in subs}))


def subcategories_of(rows, labels, words=disc_series.DEFAULT_WORDS):
    out = {}
    for row in rows:
        family = families.normalize(row["family"])
        if family not in SUBCATEGORIES:
            continue
        info = labels.get(row["material"])
        types = frozenset(info["types"]) if info else frozenset()
        if not types:
            own = disc_series.disc_type(row["description"], words)
            types = frozenset([own]) if own else frozenset()
        if types:
            out[row["material"]] = types
    return out


def single(types):
    return next(iter(types)) if types and len(types) == 1 else ""


def match(index, family, size, subcategory):
    size = int(size or 0)
    keys = ([(family, size, subcategory)] if size and subcategory else []) + ([(family, size, "")] if size else []) + \
        ([(family, 0, subcategory)] if subcategory else []) + [(family, 0, "")]
    for key in keys:
        if key in index:
            return index[key]
    return None


def rule_index(rules):
    return {(r["family"], int(r["nominal_size"] or 0), r["subcategory"] or ""): r for r in rules}


def preview_rows(rules, rows, subs):
    index = rule_index(rules)
    out = []
    for row in rows:
        family = families.normalize(row["family"])
        if not family:
            continue
        types = subs.get(row["material"], frozenset())
        rule = match(index, family, row["nominal_size"], single(types))
        out.append(dict(row, family=family, subcategory=disc_series.label(types) if types else "", rule=rule))
    return out


def changes(rows):
    found = []
    for row in rows:
        rule = row["rule"]
        if not rule or row["npk_manual"]:
            continue
        if int(row["pieces_per_cart"] or 0) != int(rule["npk"]) or int(row["lot_size"] or 0) != int(rule["lot_size"]):
            found.append((int(rule["npk"]), int(rule["lot_size"]), row["id"]))
    return found


def machine_takes(tags, types):
    return not tags or not types or bool(set(tags) & set(types))


def subcategory_choice(family, value):
    value = (value or "").upper()
    return value if value in SUBCATEGORIES.get(family, ()) else ""


def coverage(rows):
    covered, per_family = {}, {}
    for row in rows:
        if row["rule"]:
            covered[row["rule"]["id"]] = covered.get(row["rule"]["id"], 0) + 1
        stats = per_family.setdefault(row["family"], {"materials": 0, "ruled": 0, "manual": 0, "differs": 0})
        stats["materials"] += 1
        stats["ruled"] += bool(row["rule"])
        stats["manual"] += bool(row["npk_manual"])
    return covered, per_family

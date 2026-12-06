import re
import unicodedata

from .errors import PlanningError

LAYOUTS = (("housings", "Housings"), ("plates", "Plates"), ("cylinders", "Cylinders"), ("shafts", "Shafts"),
           ("discs5", "Discs 5X"), ("discs3", "Discs 3X"), ("valves", "Valves"))
MATERIAL_FAMILIES = (("CARCAÇAS", "Housings"), ("PLACAS", "Plates"), ("CILINDROS", "Cylinders"), ("EIXOS", "Shafts"),
                     ("DISCOS", "Discs"), ("VALVULAS", "Valves"))
SERIES = ("", "3X", "5X")
SCOPES = (("row", "Material of the line"), ("chain", "Material of the line or of its chain (OSU1 to OSU4)"))
FIXED_PAGES = ("premises", "paint", "a2f", "a10")
BUILTIN = (("housings", "Housings", "housings", "CARCAÇAS", "", ""),
           ("plates", "Plates", "plates", "PLACAS", "", ""),
           ("cylinders", "Cylinders", "cylinders", "CILINDROS", "", ""),
           ("shafts", "Shafts", "shafts", "EIXOS", "", ""),
           ("discs5", "Discs 5X", "discs5", "DISCOS", "5X", "PSA_G3B"),
           ("discs3", "Discs 3X", "discs3", "DISCOS", "3X", "PSA_G3B"),
           ("valves", "Valves", "valves", "VALVULAS", "", ""))
TABLES = ("needs_families", "needs_family_groups")


def builtin_rows():
    return [{"id": -(n + 1), "page_key": key, "name": name, "layout": layout, "material_family": family,
             "disc_series": series, "supply_area": area, "area_scope": "row", "sort_order": (n + 1) * 10, "builtin": 1,
             "active": 1, "groups": frozenset()} for n, (key, name, layout, family, series, area) in enumerate(BUILTIN)]


def with_groups(rows, links):
    groups = {}
    for family_id, group_id in links:
        groups.setdefault(family_id, set()).add(group_id)
    for row in rows:
        row["groups"] = frozenset(groups.get(row["id"], ()))
        row["supply_area"] = (row["supply_area"] or "").strip().upper()
    return rows


def can_see(user, family):
    if user is None or getattr(user, "admin", False):
        return True
    return not family["groups"] or bool(family["groups"] & set(getattr(user, "group_ids", ()) or ()))


def visible(user, rows):
    return [f for f in rows if f["active"] and can_see(user, f)]


def plain(text):
    return unicodedata.normalize("NFKD", (text or "").strip()).encode("ascii", "ignore").decode("ascii").casefold()


def name_taken(names, name, family_id=None):
    wanted = plain(name)
    return any(plain(other) == wanted for fid, other in names if fid != family_id)


def page_key(name, taken):
    text = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode("ascii").lower()
    base = re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:40] or "family"
    key, n = base, 2
    while key in taken or key in FIXED_PAGES:
        key, n = f"{base}-{n}", n + 1
    return key


def clean(values):
    name = (values.get("name") or "").strip()
    if not name:
        raise PlanningError("Enter the name of the family.")
    layout = values.get("layout") or ""
    if layout not in dict(LAYOUTS):
        raise PlanningError("Choose the columns of the page.")
    family = values.get("material_family") or ""
    if layout == "valves":
        family = "VALVULAS"
    if family not in dict(MATERIAL_FAMILIES):
        raise PlanningError("Choose the family of the materials.")
    series = (values.get("disc_series") or "").upper()
    series = series if series in SERIES and family == "DISCOS" else ""
    area = re.sub(r"\s+", "", values.get("supply_area") or "").upper()[:40]
    scope = values.get("area_scope") if values.get("area_scope") in dict(SCOPES) else "row"
    return name[:80], layout, family, series, area, scope


def area_index(pairs):
    found = {}
    for material, code in pairs:
        if material and code:
            found.setdefault(str(code).strip().upper(), set()).add(material)
    return {code: frozenset(members) for code, members in found.items()}


def known_areas(names, counts):
    return [(code, names.get(code, ""), counts.get(code, 0)) for code in sorted(set(names) | set(counts))]

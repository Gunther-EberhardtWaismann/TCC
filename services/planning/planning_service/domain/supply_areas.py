from relowisa_shared.parameters import DEFAULTS

SOURCE_TABLES = ("material_routings", "sap_pvbe", "sap_t001l", "material_supply_area")


def cycle_rows(frame, allowed=None):
    cycles = frame[(frame["matnr"] != "") & (frame["prvbe"] != "")]
    if allowed is not None:
        cycles = cycles[cycles["matnr"].isin(allowed)]
    grouped = cycles.groupby(["matnr", "prvbe", "rksta"]).size().reset_index(name="cycles")
    rows = [(m, a, str(c).upper(), int(n)) for m, a, c, n in grouped.itertuples(index=False, name=None)]
    return rows, int(grouped["matnr"].nunique())


def names_of(pvbe_rows):
    names = {}
    for plant, code, lgort, mrp, text in pvbe_rows:
        names.setdefault(code, {"name": text or "", "storage_location": lgort or "", "mrp": mrp or "",
                                "plant": plant or ""})
    return names


def locations_of(t001l_rows):
    locations = {}
    for plant, lgort, text, _flag in t001l_rows:
        locations[(plant, lgort)] = text or ""
        locations.setdefault(("", lgort), text or "")
    return locations


def grouped_areas(routed, area_rows):
    grouped = {}
    for material, area, category, cycles in area_rows:
        if material not in routed:
            continue
        entry = grouped.setdefault(material, {}).setdefault(area, {"cycles": 0, "categories": set()})
        entry["cycles"] += cycles or 0
        entry["categories"].add(category or "")
    return grouped


def area_item(code, info, names, locations, categories):
    known = names.get(code, {})
    lgort = known.get("storage_location", "")
    return {"code": code, "name": known.get("name", ""), "storage_location": lgort,
            "storage_name": locations.get((known.get("plant", ""), lgort)) or locations.get(("", lgort), ""),
            "mrp": known.get("mrp", ""), "cycles": info["cycles"],
            "categories": sorted(c for c in info["categories"] if c),
            "kanban": bool(info["categories"] & set(categories))}


def build(routed_rows, pvbe_rows, t001l_rows, area_rows, categories=DEFAULTS["sap.kanban_categories"]):
    routed = frozenset(r[0] for r in routed_rows)
    names, locations = names_of(pvbe_rows), locations_of(t001l_rows)
    areas = {}
    for material, per_area in grouped_areas(routed, area_rows).items():
        items = [area_item(code, info, names, locations, categories) for code, info in per_area.items()]
        items.sort(key=lambda a: (not a["kanban"], -a["cycles"], a["code"]))
        areas[material] = tuple(items)
    return {"routed": routed, "areas": areas, "names": names,
            "locations": {lgort: text for (plant, lgort), text in locations.items() if plant == ""}}


def catalog(data):
    counts = {}
    for items in data["areas"].values():
        for a in items:
            counts[a["code"]] = counts.get(a["code"], 0) + 1
    names = data["names"]
    return [(code, (names.get(code) or {}).get("name", ""), n) for code, n in sorted(counts.items())]

from collections import defaultdict

from .needs_items import VALVES
from .needs_layout import DEMAND, VALVE_COLUMNS, VALVE_CONTROL, column_index, mrp_columns, paint_columns
from .needs_limits import limits_or_estimate
from .needs_settings import DEFAULT

STOCK_KINDS = ("demand", "loc", "pos", "mp")


def number_or_none(value):
    try:
        return None if value in (None, "") else float(value)
    except (TypeError, ValueError):
        return None


def status(value, low, high):
    low, high = number_or_none(low), number_or_none(high)
    if low is None or high is None:
        return "exotic"
    return "above" if value > high else ("below" if value < low else "within")


def limited(keep, visible, any_member=False):
    if any_member:
        return lambda key, chain=(): keep(key, chain) and (visible(key) or any(visible(c) for c in chain if c))
    return lambda key, chain=(): keep(key, chain) and visible(key)


def area_rule(family, members):
    if not family.get("supply_area"):
        return lambda _material, _chain=(): True
    if family.get("area_scope") == "chain":
        return lambda material, chain=(): material in members or any(c in members for c in chain if c)
    return lambda material, _chain=(): material in members


def chain_material(item, n):
    return item["material"] if n == 0 else item[f"osu{n}"]


def chain_codes(item):
    return [item[f"osu{n}"] for n in range(1, 5)]


def stock_cell(stock, item, kind, arg, raw_location=DEFAULT.raw_location):
    if kind == "loc":
        return stock.total(item["material"], location=arg)
    if kind == "pos":
        chain, position = arg
        material = chain_material(item, chain)
        return stock.total(material, position=position) if material else None
    if kind == "mp":
        chain, types = arg
        material = chain_material(item, chain)
        return stock.total(material, location=raw_location, types=types) if material else None
    return None


def family_items(items, spec, keep):
    return [i for i in items if (i["family"] or "").upper() == spec["family"]
            and (not spec.get("disc") or (i["disc_type"] or "").upper() == spec["disc"])
            and keep(i["material"], chain_codes(i))]


def matches(item, filters):
    if filters.text and filters.text.upper() not in item["material"]:
        return False
    if filters.mp_text and filters.mp_text.upper() not in " ".join(str(code or "") for code in chain_codes(item)):
        return False
    return not filters.tn or (item["tn"] or "") == filters.tn


def control_status(stock, item, control, low, high):
    chain, position = control
    material = chain_material(item, chain)
    return status(stock.total(material, position=position) if material else 0.0, low, high)


def family_cells(spec, item, bucket, limits, stock, raw_location=DEFAULT.raw_location):
    low, high = limits
    cells = []
    for _header, kind, arg in spec["cols"]:
        if kind == "desc":
            cells.append(item["description"])
        elif kind == "demand":
            cells.append(bucket[arg] if bucket else 0.0)
        elif kind in ("min", "max"):
            cells.append(low if kind == "min" else high)
        elif kind == "osu":
            cells.append(item[f"osu{arg}"])
        elif kind == "visual":
            cells.append(control_status(stock, item, spec["control"], low, high))
        else:
            cells.append(stock_cell(stock, item, kind, arg, raw_location))
    return cells


def family_rows(spec, stock, per, items, filters, keep, forecast, settings=DEFAULT):
    items = family_items(items, spec, keep)
    columns = spec["cols"]
    page_total = sum(forecast.get(i["material"], 0.0) for i in items)
    rows = []
    for item in items:
        if not matches(item, filters):
            continue
        bucket = per.get(item["material"])
        low, high, found = limits_or_estimate(item["min_qty"], item["max_qty"], forecast.get(item["material"], 0.0),
                                              page_total, settings.estimate)
        cells = family_cells(spec, item, bucket, (low, high), stock, settings.raw_location)
        numbers = [c for (_h, kind, _a), c in zip(columns, cells) if kind in STOCK_KINDS and c]
        if not numbers and not bucket and not item["osu1"]:
            continue
        rows.append({"key": item["material"], "cells": cells, "months": bucket["months"] if bucket else {},
                     "elements": bucket["elements"] if bucket else {}, "tn": item["tn"], "estimate": found})
    demand = column_index(columns, "demand")
    rows.sort(key=lambda r: (-(r["cells"][demand] or 0), r["key"]))
    return result(columns, rows, spec["control"], "Material")


def valve_groups(items, keep):
    groups = defaultdict(list)
    for item in items:
        if (item["family"] or "").upper() == VALVES and item["osu1"]:
            groups[item["osu1"]].append(item)
    return {valve: members for valve, members in groups.items() if keep(valve, [m["material"] for m in members])}


def merged_demand(members, per):
    sums = dict.fromkeys((key for _header, key in DEMAND), 0.0)
    months, elements = defaultdict(float), defaultdict(float)
    for member in members:
        bucket = per.get(member["material"])
        if not bucket:
            continue
        for key in sums:
            sums[key] += bucket[key]
        for key, value in bucket["months"].items():
            months[key] += value
        for key, value in bucket["elements"].items():
            elements[key] += value
    return sums, months, elements


def wanted_valve(valve, members, text):
    up = text.upper()
    return not text or up in valve or any(up in m["material"] for m in members)


def valve_rows(stock, per, items, filters, keep, forecast, settings=DEFAULT):
    groups = valve_groups(items, keep)
    totals = {valve: sum(forecast.get(m["material"], 0.0) for m in members) for valve, members in groups.items()}
    page_total = sum(totals.values())
    rows = []
    for valve, members in groups.items():
        if not wanted_valve(valve, members, filters.text):
            continue
        sums, months, elements = merged_demand(members, per)
        first = members[0]
        va10, g6a = stock.total(valve, position="PSA_VA10"), stock.total(valve, position="PSA_G6A")
        low, high, found = limits_or_estimate(first["min_qty"], first["max_qty"], totals[valve], page_total,
                                              settings.estimate)
        if not (any(sums.values()) or va10 or g6a):
            continue
        cells = [first["description"]] + [sums[key] for _header, key in DEMAND] + [low, high, status(va10, low, high),
                                                                                   g6a, va10]
        rows.append({"key": valve, "cells": cells, "months": months, "elements": elements, "tn": "",
                     "estimate": found})
    rows.sort(key=lambda r: (-(r["cells"][1] or 0), r["key"]))
    return result(VALVE_COLUMNS, rows, VALVE_CONTROL, "Válvula")


def result(columns, rows, control, key_header):
    by_year_month, by_element = defaultdict(float), defaultdict(float)
    for row in rows:
        for key, value in row["months"].items():
            by_year_month[key] += value
        for key, value in row["elements"].items():
            by_element[key] += value
    demand = column_index(columns, "demand")
    return {"cols": columns, "rows": rows, "key_header": key_header, "control": control,
            "backlog": sum(row["cells"][demand] or 0 for row in rows),
            "by_year_month": by_year_month, "by_element": by_element,
            "estimated": sum(1 for row in rows if row.get("estimate")),
            "tns": sorted({row["tn"] for row in rows if row["tn"]}),
            "month_of_row": {row["key"]: row["months"] for row in rows}}


def mrp_rows(page, stock, per, filters, settings=DEFAULT):
    spec = settings.mrp_page(page)
    rows = []
    for material, bucket in per.items():
        if bucket["ctl"] != spec.controller or any(word in bucket["txt"].upper() for word in spec.exclude):
            continue
        if filters.text and filters.text.upper() not in material:
            continue
        cells = [bucket["txt"]] + [bucket[key] for _header, key in DEMAND]
        cells += [stock.total(material, location=location, counted=False) for location in settings.locations]
        cells.append(stock.positions(material, settings.paint_positions, counted=False))
        cells.append(stock.positions(material, spec.assembly, counted=False))
        rows.append({"key": material, "cells": cells, "months": bucket["months"], "elements": bucket["elements"],
                     "tn": ""})
    rows.sort(key=lambda r: (-(r["cells"][1] or 0), r["key"]))
    found = result(mrp_columns(settings.locations), rows, None, "Material")
    found["pie"] = sorted(((r["key"], sum(r["months"].values())) for r in rows),
                          key=lambda kv: -kv[1])[:settings.top_pie]
    return found


def paint_rows(stock, info, filters, allowed=None, settings=DEFAULT):
    positions = settings.paint_positions
    rows, by_planner = [], defaultdict(lambda: [0.0] * len(positions))
    for material in stock.materials():
        quantities = [stock.positions(material, (position,), counted=False) for position in positions]
        if not any(quantities):
            continue
        description, controller = info.get(material, ("", ""))
        if allowed is not None and str(controller or "").strip().upper() not in allowed:
            continue
        if filters.planner and filters.planner != controller:
            continue
        if filters.text and filters.text.upper() not in material:
            continue
        rows.append({"key": material, "cells": [description or "", *quantities, controller or ""]})
        for n, quantity in enumerate(quantities):
            by_planner[controller or "—"][n] += quantity
    rows.sort(key=lambda r: r["key"])
    last = len(positions) + 1
    planners = sorted({r["cells"][last] for r in rows if r["cells"][last]})
    return {"cols": paint_columns(settings.paint_bins), "rows": rows, "key_header": "MATNR",
            "by_planner": sorted(by_planner.items()), "planners": planners,
            "steps": [header for header, _position in settings.paint_bins],
            "totals": [sum(r["cells"][n + 1] for r in rows) for n in range(len(positions))]}

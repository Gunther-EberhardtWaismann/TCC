from collections import defaultdict
from datetime import datetime
from types import MappingProxyType

from relowisa_shared.parameters import DEFAULTS

TYPE_ASSEMBLY = "A"
TYPE_EXPORT = "E"
TYPE_LABELS = MappingProxyType({TYPE_ASSEMBLY: "Assembly", TYPE_EXPORT: "Export"})
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def assembly_elements(values=DEFAULTS):
    return tuple(values["schedule.assembly_elements"])


def export_elements(values=DEFAULTS):
    return tuple(values["schedule.export_elements"])


def demand_elements(values=DEFAULTS):
    return tuple(dict.fromkeys(assembly_elements(values) + export_elements(values)))


def upper_elements(values=DEFAULTS):
    return tuple(dict.fromkeys(e.upper() for e in demand_elements(values)))


def element_types(values=DEFAULTS):
    types = {e.upper(): TYPE_ASSEMBLY for e in assembly_elements(values)}
    types.update({e.upper(): TYPE_EXPORT for e in export_elements(values)})
    return types


def element_type(element, types=None):
    return (element_types() if types is None else types).get((element or "").strip().upper())


def horizons_of(values=DEFAULTS):
    return tuple(int(h) for h in values["schedule.horizons"])


def default_horizon(values=DEFAULTS):
    options = horizons_of(values)
    chosen = int(values["schedule.default_horizon"])
    return chosen if chosen in options or not options else options[0]


def produced_of(row):
    mark = row.get("done")
    if not mark:
        return 0
    return row["to_produce"] if mark.get("quantity") is None else int(mark["quantity"])


def carry_excess(rows):
    by_material = defaultdict(list)
    for r in rows:
        by_material[r["material"]].append(r)
    for lines in by_material.values():
        lines.sort(key=lambda r: (r["date"], 0 if r["type"] == TYPE_ASSEMBLY else 1))
        carry, source = 0, None
        for r in lines:
            need, made = r["to_produce"], r["produced"]
            use = min(carry, max(0, need - made))
            r["covered"], r["covered_from"] = use, (source if use else None)
            r["remaining"] = max(0, need - made - use)
            r["excess"] = max(0, made - need)
            carry -= use
            if r["excess"]:
                if not carry:
                    source = r["date"]
                carry += r["excess"]
            elif not carry:
                source = None


def hidden_materials(sql_rows, registered, rule):
    return {material for material, _day, _element, _qty, _customers, description in sql_rows
            if not rule.is_finished(material, description, registered.get(material, ""))}


def aggregate(visible, registered, types=None):
    types = element_types() if types is None else types
    aggregated = {}
    for material, day, element, qty, customers, description in visible:
        kind = element_type(element, types)
        if kind is None:
            continue
        entry = aggregated.setdefault((material, day, kind), {
            "material": material, "date": day, "type": kind, "quantity": 0.0, "elements": set(), "customers": set(),
            "description": " ".join((description or registered.get(material, "") or "").split())})
        entry["quantity"] += float(qty or 0)
        entry["elements"].add(element)
        for customer in (customers or "").split(","):
            if customer.strip():
                entry["customers"].add(customer.strip())
    return aggregated


def schedule_rows(aggregated, stocks, base_date):
    by_material = {}
    for entry in aggregated.values():
        by_material.setdefault(entry["material"], []).append(entry)
    rows = []
    for material, entries in by_material.items():
        stock = stocks.get(material, 0.0)
        cumulative = 0.0
        entries.sort(key=lambda e: (e["date"], 0 if e["type"] == TYPE_ASSEMBLY else 1))
        for entry in entries:
            cumulative += entry["quantity"]
            to_produce = max(0.0, min(entry["quantity"], cumulative - stock))
            try:
                day = datetime.strptime(entry["date"], "%Y-%m-%d").date()
            except ValueError:
                continue
            rows.append({
                "date": entry["date"], "days": (day - base_date).days, "weekday": WEEKDAYS[day.weekday()],
                "type": entry["type"], "material": material, "description": entry["description"],
                "quantity": int(round(entry["quantity"])), "stock": int(round(stock)),
                "to_produce": int(round(to_produce)), "elements": sorted(entry["elements"]),
                "customers": sorted(entry["customers"]),
            })
    return rows


def with_marks(rows, done):
    for r in rows:
        r["done"] = done.get((r["material"], r["date"], r["type"]))
        r["produced"] = produced_of(r)
    carry_excess(rows)
    for r in rows:
        r["finished"] = bool(r["done"]) and r["produced"] >= r["to_produce"]
        r["covered_full"] = bool(r["covered"]) and r["remaining"] == 0 and not r["finished"]
    return [r for r in rows if not r["finished"] and not r["covered_full"]]


def summary(rows, open_rows, covered, exists, hidden):
    def total(kind, key):
        return sum(r[key] for r in open_rows if r["type"] == kind)

    return {
        "rows": len(open_rows), "materials": len({r["material"] for r in open_rows}),
        "overdue": sum(1 for r in open_rows if r["days"] < 0),
        "done_rows": sum(1 for r in rows if r["finished"]),
        "assembly_rows": sum(1 for r in open_rows if r["type"] == TYPE_ASSEMBLY),
        "assembly_qty": total(TYPE_ASSEMBLY, "remaining"),
        "export_rows": sum(1 for r in open_rows if r["type"] == TYPE_EXPORT),
        "export_qty": total(TYPE_EXPORT, "remaining"),
        "covered_rows": covered, "to_produce_qty": sum(r["remaining"] for r in open_rows),
        "partial_rows": sum(1 for r in open_rows if r["produced"] > 0),
        "excess_rows": sum(1 for r in rows if r["covered"]),
        "excess_full_rows": sum(1 for r in rows if r["covered_full"]),
        "produced_qty": sum(r["produced"] for r in rows),
        "exists_in_database": exists, "hidden_materials": hidden,
    }


def build(sql_rows, registered, stocks, done, base_date, horizon_days, rule, types=None):
    hidden = hidden_materials(sql_rows, registered, rule)
    aggregated = aggregate([r for r in sql_rows if r[0] not in hidden], registered, types)
    rows = schedule_rows(aggregated, stocks, base_date)
    if horizon_days:
        rows = [r for r in rows if r["days"] <= horizon_days]
    covered = sum(1 for r in rows if r["to_produce"] <= 0)
    rows = [r for r in rows if r["to_produce"] > 0]
    rows.sort(key=lambda r: (r["date"], 0 if r["to_produce"] > 0 else 1, 0 if r["type"] == TYPE_ASSEMBLY else 1,
                             r["material"]))
    open_rows = with_marks(rows, done)
    return {"rows": rows, "summary": summary(rows, open_rows, covered, bool(sql_rows), len(hidden))}


def parse_produced(data):
    if "produced" in data:
        raw = str(data.get("produced") if data.get("produced") is not None else "").strip().replace(",", ".")
        produced = float(raw) if raw else 0.0
    else:
        produced = float(data.get("qty") or 0) if data.get("done", True) else 0.0
    if produced < 0 or produced != produced or produced > 10 ** 9:
        raise ValueError(produced)
    return int(round(produced))


def horizon_choice(value, values=DEFAULTS):
    return value if value in horizons_of(values) or value == 0 else default_horizon(values)

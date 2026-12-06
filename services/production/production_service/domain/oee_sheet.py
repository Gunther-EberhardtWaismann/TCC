from datetime import datetime
from types import MappingProxyType

from relowisa_shared.parameters import DEFAULTS

SHIFT_ORDER = (3, 1, 2)
SHIFT_NAMES = MappingProxyType({1: "1st shift", 2: "2nd shift", 3: "3rd shift"})
STAFF_ROLES = (("PE", "Process engineer"), ("LT", "Team leader"), ("OP", "Operator"))
CATEGORIES = (
    ("programmed", "Programmed stops"),
    ("setup", "Setup"),
    ("technical", "Technical deviations"),
    ("tool", "Broken tool"),
    ("organizational", "Organizational deviations"),
)
CATEGORY_FIELD = MappingProxyType({"programmed": "r_programmed", "setup": "r_setup", "technical": "r_technical",
                                   "tool": "r_tool", "organizational": "r_organizational"})
HEADER_FIELDS = ("process",)
MINUTE_FIELDS = (("stop_min", "stop"), ("setup_min", "setup"), ("tech_min", "tech"), ("org_min", "org"))
REASON_FIELDS = (("r_programmed", "rp"), ("r_setup", "rs"), ("r_technical", "rt"), ("r_tool", "rl"),
                 ("r_organizational", "ro"))


def number(value):
    try:
        text = str(value).strip().replace(",", ".")
        return float(text) if text else 0.0
    except (TypeError, ValueError):
        return 0.0


def parse_day(text):
    try:
        return datetime.strptime(str(text)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def blank_row(shift, seq, label, minutes):
    return {"shift": shift, "seq": seq, "label": label, "slot_minutes": float(minutes), "stop_min": 0.0,
            "setup_min": 0.0, "tech_min": 0.0, "org_min": 0.0, "r_programmed": "", "r_setup": "",
            "r_technical": "", "r_tool": "", "r_organizational": "", "note": "", "items": []}


def shift_rank(shift):
    return SHIFT_ORDER.index(shift) if shift in SHIFT_ORDER else 99


def ordered(rows):
    return sorted(rows, key=lambda r: (shift_rank(r["shift"]), r["seq"]))


def rows_from_layout(layout):
    rows = []
    for shift, slots in layout.items():
        rows.extend(blank_row(shift, seq, label, minutes) for seq, label, minutes in slots)
    return ordered(rows)


def item_materials(rows):
    return [i["material"] for r in rows for i in r["items"]]


def row_has_data(row):
    return bool(row["stop_min"] or row["setup_min"] or row["tech_min"] or row["org_min"]
                or row["items"] or row["note"])


def weighted_cycle(items, tcs):
    if not items or any(not tcs.get(i["material"]) for i in items):
        return None
    pieces = sum(number(i["good"]) + number(i["scrap"]) for i in items)
    if pieces > 0:
        return sum(tcs[i["material"]] * (number(i["good"]) + number(i["scrap"])) for i in items) / pieces
    return sum(tcs[i["material"]] for i in items) / len(items)


def calc_row(row, tcs):
    items = [i for i in row["items"] if i["material"]]
    good = sum(number(i["good"]) for i in items)
    scrap = sum(number(i["scrap"]) for i in items)
    missing = sorted({i["material"] for i in items if not tcs.get(i["material"])})
    produced_min = sum(tcs.get(i["material"], 0) * (number(i["good"]) + number(i["scrap"])) for i in items)
    wtc = weighted_cycle(items, tcs)
    stop = number(row["stop_min"])
    available = max(0.0, row["slot_minutes"] - stop)
    loss = number(row["setup_min"]) + number(row["tech_min"]) + number(row["org_min"])
    target = (available / wtc) if wtc else None
    oee = (good / target) if target else None
    perf = (1 - (loss + produced_min) / available) if available > 0 and wtc else None
    row.update({"good": good, "scrap": scrap, "wtc": wtc, "available": available, "target": target, "oee": oee,
                "loss": loss, "perf_loss": perf, "produced_min": produced_min, "missing_tc": missing,
                "status": None if target is None else ("ok" if good >= target else "below")})
    return row


def summarise(rows):
    counted = [r for r in rows if r["target"]]
    target = sum(r["target"] for r in counted)
    good = sum(r["good"] for r in rows)
    minutes = sum(r["slot_minutes"] for r in rows)
    stops = sum(number(r["stop_min"]) for r in rows)
    loss = sum(r["loss"] for r in rows)
    produced = sum(r["produced_min"] for r in rows)
    available = minutes - stops
    return {"minutes": minutes, "stops": stops, "good": good, "scrap": sum(r["scrap"] for r in rows),
            "target": target, "setup": sum(number(r["setup_min"]) for r in rows),
            "tech": sum(number(r["tech_min"]) for r in rows), "org": sum(number(r["org_min"]) for r in rows),
            "loss": loss, "oee": (good / target) if target else None,
            "perf_loss": (1 - (loss + produced) / available) if target and available > 0 else None,
            "has_data": any(row_has_data(r) for r in rows)}


def cumulate(shift_rows):
    total_target = total_actual = 0.0
    seen = False
    for r in shift_rows:
        if r["target"] is not None or r["good"]:
            seen = True
        total_target += r["target"] or 0
        total_actual += r["good"]
        r["cum_target"] = total_target if seen else None
        r["cum_actual"] = total_actual if seen else None


def calculate(rows, tcs):
    shifts = {}
    for row in rows:
        calc_row(row, tcs)
        shifts.setdefault(row["shift"], []).append(row)
    totals = {}
    for shift, shift_rows in shifts.items():
        cumulate(shift_rows)
        totals[shift] = summarise(shift_rows)
    counted = [r for r in rows if totals[r["shift"]]["target"]]
    day = summarise(rows)
    counted_minutes = sum(t["minutes"] for t in totals.values() if t["target"])
    if counted_minutes and day["target"]:
        available = counted_minutes - sum(t["stops"] for t in totals.values() if t["target"])
        produced = sum(r["produced_min"] for r in counted)
        day["perf_loss"] = (1 - (day["loss"] + produced) / available) if available > 0 else None
    return totals, day


def item_count(rows, most=DEFAULTS["oee.max_items"]):
    return max([int(most)] + [int(i["pos"]) for r in rows for i in r["items"]])


def parse_form(get, template_rows, most=DEFAULTS["oee.max_items"]):
    rows = []
    most = item_count(template_rows, most)
    for t in template_rows:
        key = f"{t['shift']}_{t['seq']}"
        row = blank_row(t["shift"], t["seq"], t["label"], t["slot_minutes"])
        for field, name in MINUTE_FIELDS:
            row[field] = max(0.0, number(get(f"{name}_{key}")))
        for field, name in REASON_FIELDS:
            row[field] = get(f"{name}_{key}")
        row["note"] = get(f"note_{key}")
        for k in range(1, int(most) + 1):
            material = get(f"pn_{key}_{k}").upper().replace(" ", "")
            good, scrap = max(0.0, number(get(f"good_{key}_{k}"))), max(0.0, number(get(f"scrap_{key}_{k}")))
            if material or good or scrap:
                row["items"].append({"pos": k, "material": material, "good": good, "scrap": scrap})
        rows.append(row)
    return rows


def parse_meta(get):
    staffing = {}
    for shift in SHIFT_ORDER:
        for kind in ("planned", "real"):
            for role, _label in STAFF_ROLES:
                value = get(f"staff_{shift}_{kind}_{role}")
                if value != "":
                    staffing[f"{shift}_{kind}_{role}"] = value
    meta = {name: get(name) for name in HEADER_FIELDS}
    meta.update(notes=get("notes"), staffing=staffing)
    return meta


def with_header_defaults(meta, defaults, refresh):
    for key in HEADER_FIELDS:
        if refresh or not meta["id"] or not meta[key]:
            meta[key] = defaults[key]
    return meta


def month_totals(days):
    target = sum(d["target"] for d in days)
    good = sum(d["good"] for d in days if d["target"])
    return {"oee": (good / target) if target else None, "good": sum(d["good"] for d in days),
            "scrap": sum(d["scrap"] for d in days), "loss": sum(d["loss"] for d in days),
            "sheets": sum(1 for d in days if d["saved"])}


def rounded(value):
    return None if value is None else round(value, 6)


def plain(values):
    return {k: rounded(v) if isinstance(v, float) else v for k, v in values.items()}


def calculation_payload(totals, day, rows, tcs=None):
    result = {"rows": {}, "shifts": {}, "day": plain(day), "tcs": {k: rounded(float(v or 0)) for k, v in (tcs or {}).items()}}
    for r in rows:
        result["rows"][f"{r['shift']}_{r['seq']}"] = {
            "wtc": rounded(r["wtc"]), "target": rounded(r["target"]), "good": r["good"], "scrap": r["scrap"],
            "oee": rounded(r["oee"]), "status": r["status"], "cum_target": rounded(r.get("cum_target")),
            "cum_actual": r.get("cum_actual"), "perf_loss": rounded(r["perf_loss"]), "missing": r["missing_tc"],
            "loss": r["loss"]}
    for shift, values in totals.items():
        result["shifts"][str(shift)] = plain(values)
    return result


def layout_text(slots):
    return "\n".join(f"{label} | {int(minutes) if float(minutes).is_integer() else minutes}"
                     for _seq, label, minutes in slots)


def parse_layout(text):
    parsed = []
    for line in (text or "").replace("\r", "").split("\n"):
        label, _sep, minutes = line.partition("|")
        label = label.strip()
        if label and number(minutes) > 0:
            parsed.append((label, number(minutes)))
    return parsed

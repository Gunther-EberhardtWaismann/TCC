import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from types import MappingProxyType

from relowisa_shared.parameters import DEFAULTS

from .goal_names import key as goal_key

SHIFT_INDEX = MappingProxyType({3: 0, 1: 1, 2: 2})
ASSEMBLY_WORDS = DEFAULTS["oee.assembly_words"]


def slot_start(label):
    m = re.match(r"\s*(\d{1,2}):(\d{2})", label or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else 0


def order_key(shift, slot):
    start = slot_start(slot)
    if shift == 3 and start >= 20 * 60:
        start -= 24 * 60
    return (SHIFT_INDEX.get(shift, 3), start)


def is_assembly(process, words=ASSEMBLY_WORDS):
    starts = tuple(w.strip().lower() for w in words if w and w.strip())
    return bool(starts) and (process or "").strip().lower().startswith(starts)


def area_of(process, words=ASSEMBLY_WORDS):
    return "assembly" if is_assembly(process, words) else "machining"


def shift_number(text):
    m = re.search(r"(\d)", str(text or ""))
    return int(m.group(1)) if m else 0


def as_float(value):
    try:
        return float(value) if value is not None else 0.0
    except (TypeError, ValueError):
        return 0.0


def month_range(month):
    first = datetime.strptime(month + "-01", "%Y-%m-%d").date()
    last = date(first.year + (first.month == 12), first.month % 12 + 1, 1) - timedelta(days=1)
    return first, last


def by_code(mae):
    return (len(mae), mae)


def narrow(facts, pdcl=(), process=(), mae=()):
    def written(chosen, present):
        by_upper = {str(v).upper(): v for v in present}
        out = []
        for v in chosen:
            v = by_upper.get(str(v).upper(), v)
            if v not in out:
                out.append(v)
        return out

    def keep(chosen, listed, present):
        return [v for v in written(chosen, present) if v in listed or v not in present]

    lines = {f["pdcl"] for f in facts if f["pdcl"]}
    pdcl = written(pdcl, lines)
    in_line = [f for f in facts if not pdcl or f["pdcl"] in pdcl]
    processes = {f["process"] for f in in_line if f["process"]}
    process = keep(process, processes, {f["process"] for f in facts})
    in_process = [f for f in in_line if not process or f["process"] in process]
    machines = {f["mae"] for f in in_process}
    mae = keep(mae, machines, {f["mae"] for f in facts})
    choices = {"pdcl": sorted(lines | set(pdcl)), "process": sorted(processes | set(process)),
               "mae": sorted(machines | set(mae), key=by_code)}
    return choices, pdcl, process, mae


def options(facts, pdcl=(), process=()):
    return narrow(facts, pdcl, process)[0]


def filter_facts(facts, pdcl=(), process=(), mae=(), day_from=None, day_to=None):
    out = []
    for f in facts:
        if pdcl and f["pdcl"] not in pdcl:
            continue
        if process and f["process"] not in process:
            continue
        if mae and f["mae"] not in mae:
            continue
        if day_from and f["day"] < day_from:
            continue
        if day_to and f["day"] > day_to:
            continue
        out.append(f)
    return out


def totals(facts):
    good = sum(f["good"] for f in facts)
    with_target = [f for f in facts if f["target"]]
    target = sum(f["target"] for f in with_target)
    return {"good": good, "nc": sum(f["nc"] for f in facts), "target": target,
            "oee": (sum(f["good"] for f in with_target) / target) if target else None,
            "setup": sum(f["setup"] for f in facts), "tech": sum(f["tech"] for f in facts),
            "org": sum(f["org"] for f in facts), "stop": sum(f["stop"] for f in facts)}


def goal_maps(goal_rows):
    exact, folded = {}, {}
    for process, day, pieces in goal_rows:
        exact[(process, day)] = as_float(pieces)
        folded.setdefault((goal_key(process), day), as_float(pieces))
    return exact, folded


def goal_of(maps, process, day):
    exact, folded = maps
    return exact.get((process, day), folded.get((goal_key(process), day), 0.0))


def daily_goals(facts, goal_rows):
    process_by_day = defaultdict(set)
    for f in facts:
        if f["process"]:
            process_by_day[f["day"]].add(f["process"])
    maps = goal_maps(goal_rows)
    return {day: max([goal_of(maps, p, day) for p in processes] + [0.0]) for day, processes in process_by_day.items()}


def process_of(fact):
    return fact["process"] or "—"


def process_names(facts):
    return sorted({process_of(f) for f in facts}, key=lambda name: (name == "—", name.casefold()))


def goals_by_process(facts, goal_rows):
    days = defaultdict(set)
    for f in facts:
        days[process_of(f)].add(f["day"])
    maps = goal_maps(goal_rows)
    return {p: {d: goal_of(maps, p, d) for d in found} for p, found in days.items()}


def by_day_process(facts, days):
    index = {d: i for i, d in enumerate(days)}
    out = {}
    for f in facts:
        i = index.get(f["day"])
        if i is None:
            continue
        entry = out.setdefault(process_of(f), {"good": [0.0] * len(days), "nc": [0.0] * len(days)})
        entry["good"][i] += f["good"]
        entry["nc"][i] += f["nc"]
    return out


def good_by_process(facts):
    found = defaultdict(float)
    for f in facts:
        found[process_of(f)] += f["good"]
    return dict(found)


def days_between(first, last):
    a = datetime.strptime(first, "%Y-%m-%d").date()
    b = datetime.strptime(last, "%Y-%m-%d").date()
    return [(a + timedelta(days=n)).isoformat() for n in range((b - a).days + 1)]


def goal_summary(goals, first, last, today):
    yesterday = (today - timedelta(days=1)).isoformat()
    until = sum(v for d, v in goals.items() if first <= d <= min(last, yesterday))
    return until, sum(v for d, v in goals.items() if first <= d <= last)


def first_part(items):
    return next((i[0] for i in items if i[0]), "")


def setup_changes(facts):
    per_machine = defaultdict(list)
    for f in facts:
        pn = first_part(f["items"])
        if pn:
            per_machine[f["mae"]].append((f["day"], f["key"], pn))
    result = defaultdict(int)
    for rows in per_machine.values():
        rows.sort()
        previous = None
        for day, _key, pn in rows:
            if previous is not None and pn != previous:
                result[day] += 1
            previous = pn
    return result


def by_day(facts, days):
    index = {d: {"good": 0.0, "nc": 0.0, "setup": 0.0, "setups": 0} for d in days}
    for f in facts:
        e = index.get(f["day"])
        if e:
            e["good"] += f["good"]
            e["nc"] += f["nc"]
            e["setup"] += f["setup"]
    for d, n in setup_changes(facts).items():
        if d in index:
            index[d]["setups"] = n
    return [dict(index[d], day=d) for d in days]


def oee_by_day(facts, days):
    index = {d: [0.0, 0.0] for d in days}
    for f in facts:
        found = index.get(f["day"])
        if found is not None and f["target"]:
            found[0] += f["good"]
            found[1] += f["target"]
    return [(good / target) if target else None for good, target in (index[d] for d in days)]


def losses_by_machine(facts):
    groups = defaultdict(lambda: {"stop": 0.0, "setup": 0.0, "tech": 0.0, "org": 0.0})
    for f in facts:
        found = groups[f["mae"]]
        for key in found:
            found[key] += as_float(f.get(key))
    return [(mae, groups[mae]) for mae in sorted(groups, key=by_code)]


def by_day_shift(facts, days):
    index = {d: i for i, d in enumerate(days)}
    out = {}
    for f in facts:
        i = index.get(f["day"])
        if i is None:
            continue
        shift = f["shift"] if f["shift"] in (1, 2, 3) else 0
        out.setdefault(shift, [0.0] * len(days))[i] += f["good"]
    return out


def machine_oee(facts, metas):
    groups = defaultdict(list)
    for f in facts:
        groups[f["mae"]].append(f)
    rows = []
    for mae in sorted(groups, key=by_code):
        group = groups[mae]
        t = totals(group)
        meta = metas.get(str(mae).strip().upper())
        rows.append({"mae": mae, "oee": t["oee"], "meta": meta or None, "target": t["target"]})
    weighted = [(r["meta"], r["target"]) for r in rows if r["meta"] and r["target"]]
    weight = sum(target for _meta, target in weighted)
    t = totals(facts)
    total = {"oee": t["oee"], "meta": (sum(meta * target for meta, target in weighted) / weight) if weight else None}
    return rows, total


def slot_order(facts):
    order = {}
    for f in facts:
        order[f["slot"]] = min(order.get(f["slot"], (9, 9999)), f["key"])
    return sorted(order, key=lambda s: order[s])


def machine_codes(facts):
    return sorted({f["mae"] for f in facts}, key=by_code)


def metric_value(group, metric):
    t = totals(group)
    return {"good": t["good"], "nc": t["nc"], "oee": t["oee"], "setup": t["setup"], "tech": t["tech"],
            "org": t["org"]}[metric]


def pivot(facts, metric):
    groups = defaultdict(list)
    for f in facts:
        groups[(f["slot"], f["mae"])].append(f)
    slots, maes = slot_order(facts), machine_codes(facts)
    cells, titles = {}, {}
    for cell, group in groups.items():
        cells[cell] = metric_value(group, metric)
        reasons = []
        for f in group:
            for r in f["reasons"]:
                if r not in reasons:
                    reasons.append(r)
        titles[cell] = "; ".join(reasons)
    slot_totals = {s: metric_value([f for f in facts if f["slot"] == s], metric) for s in slots}
    mae_totals = {m: metric_value([f for f in facts if f["mae"] == m], metric) for m in maes}
    return slots, maes, cells, titles, slot_totals, mae_totals, metric_value(facts, metric)


def pack(group):
    t = totals(group)
    return (t["good"], t["oee"], t["setup"], t["tech"], t["org"])


def hour_matrix(facts):
    groups = defaultdict(list)
    for f in facts:
        groups[(f["slot"], f["mae"])].append(f)
    slots, maes = slot_order(facts), machine_codes(facts)
    cells = {k: pack(g) for k, g in groups.items()}
    slot_totals = {s: pack([f for f in facts if f["slot"] == s]) for s in slots}
    mae_totals = {m: pack([f for f in facts if f["mae"] == m]) for m in maes}
    return slots, maes, cells, slot_totals, mae_totals, pack(facts)


def setup_report(facts, days):
    per_slot = defaultdict(float)
    for f in facts:
        per_slot[(f["day"], f["slot"])] = max(per_slot[(f["day"], f["slot"])], f["setup"])
    total = defaultdict(float)
    for (day, _slot), v in per_slot.items():
        total[day] += v
    rows = sorted((f for f in facts if any(i[0] for i in f["items"])), key=lambda f: (f["day"], f["key"], f["mae"]))
    changes = defaultdict(int)
    previous = None
    for f in rows:
        pn = first_part(f["items"])
        if previous is not None and pn != previous:
            changes[f["day"]] += 1
        previous = pn
    out = []
    for d in days:
        n = changes.get(d, 0)
        out.append({"day": d, "setup": total.get(d, 0.0), "setups": n, "avg": (total.get(d, 0.0) / n) if n else 0.0})
    return out


def group_table(facts, field):
    groups = defaultdict(list)
    for f in facts:
        groups[f[field]].append(f)
    rows = []
    for name, group in groups.items():
        t = totals(group)
        rows.append({"name": name, "good": t["good"], "nc": t["nc"], "oee": t["oee"], "setup": t["setup"],
                     "tech": t["tech"], "org": t["org"]})
    rows.sort(key=lambda r: by_code(r["name"]) if field == "mae" else r["name"])
    return rows, totals(facts)


def by_month(facts):
    per = defaultdict(list)
    for f in facts:
        per[f["day"][:7]].append(f)
    months_sorted = sorted(per)
    grid = defaultdict(float)
    for f in facts:
        grid[(f["pdcl"] or "—", f["day"][:7])] += f["good"]
    pdcls = sorted({k[0] for k in grid})
    return months_sorted, {m: totals(per[m]) for m in months_sorted}, pdcls, grid


def by_type(facts):
    acc = defaultdict(float)
    for f in facts:
        acc[f["process"] or "—"] += f["good"]
    return sorted(acc.items(), key=lambda kv: -kv[1])


def matrix_by(facts, period):
    cells = defaultdict(lambda: [0.0, 0.0])
    for f in facts:
        row = (f["pdcl"], f["process"], f["mae"])
        cells[(row, period(f["day"]))][0] += f["good"]
        cells[(row, period(f["day"]))][1] += f["nc"]
    keys = sorted({k for k, _period in cells}, key=lambda k: (k[0], k[1], by_code(k[2])))
    return keys, cells


def matrix_months(facts, month_list=()):
    return matrix_by(facts, lambda day: day[:7])


def matrix(facts, days=()):
    return matrix_by(facts, lambda day: day)


def by_pn(facts):
    acc = defaultdict(lambda: [0.0, 0.0])
    for f in facts:
        for pn, good, nc in f["items"]:
            acc[pn][0] += good
            acc[pn][1] += nc
    return sorted(((pn, g, n) for pn, (g, n) in acc.items() if g or n), key=lambda x: -x[1])


def month_choice(wanted, available, today_month):
    if wanted in available:
        return wanted
    return today_month if today_month in available else (available[0] if available else today_month)


def iso_day(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        return ""

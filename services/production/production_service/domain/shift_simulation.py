from collections import defaultdict
from dataclasses import dataclass, field
from types import MappingProxyType

from .indicator_measures import by_code, goal_maps, goal_of

SHIFTS = (3, 1, 2)
MODES = ("others", "all")
LONGEST = 12
CLOSE = 1e-6


@dataclass(frozen=True)
class Cycles:
    specific: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))
    general: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))

    def listed(self):
        return frozenset(material for material, _mae in self.specific)

    def own(self, material, mae):
        return self.specific.get((str(material).upper(), str(mae)))

    def base(self, material):
        return self.general.get(str(material).upper())

    def time(self, material, mae):
        return self.own(material, mae) or self.base(material) or 0.0


NO_CYCLES = Cycles()


def month_add(month, step):
    total = int(month[:4]) * 12 + int(month[5:7]) - 1 + step
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def default_months(today, count):
    current = f"{today.year:04d}-{today.month:02d}"
    return month_add(current, -max(1, count)), month_add(current, -1)


def span(first, last, longest=LONGEST):
    if first > last:
        first, last = last, first
    months = [first]
    while months[-1] < last and len(months) < longest:
        months.append(month_add(months[-1], 1))
    return months


def rank(shift):
    return SHIFTS.index(shift) if shift in SHIFTS else len(SHIFTS)


def process_order(process):
    return (not process, process.casefold())


def row_order(row):
    return process_order(row["process"]) + (by_code(row["mae"]), rank(row["shift"]))


def fact_pace(f, cycles):
    if f.get("wtc"):
        return f["wtc"]
    items = [(material, good + nc) for material, good, nc in f["items"] if material]
    times = [cycles.time(material, f["mae"]) for material, _pieces in items]
    if not items or not all(times):
        return None
    pieces = sum(q for _material, q in items)
    if pieces > 0:
        return sum(t * q for t, (_material, q) in zip(times, items)) / pieces
    return sum(times) / len(times)


def records(facts, cycles=NO_CYCLES):
    groups = {}
    for f in facts:
        shift = f["shift"] if f["shift"] in SHIFTS else 0
        key = (f["process"] or "", f["mae"], shift)
        group = groups.get(key)
        if group is None:
            group = groups[key] = {"process": key[0], "pdcl": "", "mae": f["mae"], "shift": shift, "days": set(),
                                   "good": 0.0, "nc": 0.0, "good_t": 0.0, "target": 0.0, "materials": set(),
                                   "lots": defaultdict(float), "loose": 0.0, "paced": 0.0, "minutes": 0.0}
        group["pdcl"] = group["pdcl"] or f["pdcl"] or ""
        group["days"].add(f["day"])
        group["good"] += f["good"]
        group["nc"] += f["nc"]
        if f["target"]:
            group["good_t"] += f["good"]
            group["target"] += f["target"]
            pace = fact_pace(f, cycles)
            if pace:
                group["paced"] += f["target"]
                group["minutes"] += f["target"] * pace
        listed = 0.0
        for material, good, _nc in f["items"]:
            if material:
                group["lots"][material] += good
                listed += good
        group["loose"] += max(0.0, f["good"] - listed)
        group["materials"].update(material for material, _good, _nc in f["items"] if material)
    found = [dict(g, days=frozenset(g["days"]), materials=frozenset(g["materials"]),
                  lots=tuple(sorted((m, q) for m, q in g["lots"].items() if q > 0)),
                  pace=g["minutes"] / g["paced"] if g["paced"] else None) for g in groups.values()]
    return tuple(sorted(found, key=row_order))


def removal_keys(values):
    found = set()
    for value in values:
        mae, _sep, shift = str(value or "").partition(":")
        if mae.strip() and shift.strip().isdigit() and int(shift) in SHIFTS:
            found.add((mae.strip(), int(shift)))
    return frozenset(found)


def reference(row, metas, limit, override=None):
    if override:
        return override
    return max(limit, metas.get(str(row["mae"]).strip().upper()) or 0.0)


def eligible(row):
    return not row["removed"] and row["shift"] in SHIFTS and row["target"] > 0


def can_take(row, gone, mode, picked=False):
    if row["process"] != gone["process"] or not eligible(row):
        return False
    if picked:
        return row["chosen"]
    return mode == "all" or row["mae"] != gone["mae"]


def lots_of(row):
    found = list(row.get("lots") or ())
    loose = row.get("loose", row["good"] if not found else 0.0)
    if loose > CLOSE:
        found.append(("", loose))
    return found


def made_by_machine(rows):
    made = defaultdict(set)
    for row in rows:
        made[row["mae"]].update(str(m).upper() for m in row["materials"])
    return made


def piece_cost(material, row, cycles, made):
    if not material:
        return 1.0
    own = cycles.own(material, row["mae"])
    code = str(material).upper()
    if not own and code in cycles.listed() and code not in made.get(row["mae"], ()):
        return None
    minutes = own or cycles.base(material)
    pace = row.get("pace")
    return minutes / pace if minutes and pace else 1.0


def plan(rows, removed, mode, refs, chosen=frozenset(), cycles=NO_CYCLES):
    out = []
    for row in rows:
        ref = refs(row)
        target, made = row["target"], row["good_t"]
        at_ref = target * ref
        out.append(dict(row, ref=ref, oee=made / target if target else None,
                        capacity=max(at_ref, made) + row["good"] - made, free=max(0.0, at_ref - made),
                        removed=row["shift"] in SHIFTS and (row["mae"], row["shift"]) in removed,
                        extra=0.0, load=0.0, absorbed=0.0, deficit=0.0, orphan=0.0, need=0.0, offered=0, fit=0))
    for row in out:
        row["chosen"] = eligible(row) and (row["mae"], row["shift"]) in chosen
    picked = {row["process"] for row in out if row["chosen"]}
    made = made_by_machine(out)
    left = [row["free"] for row in out]
    for gone in out:
        if not gone["removed"]:
            continue
        takers = [i for i, row in enumerate(out) if can_take(row, gone, mode, gone["process"] in picked)]
        for material, pieces in lots_of(gone):
            costs = [(i, piece_cost(material, out[i], cycles, made)) for i in takers]
            able = [(i, cost) for i, cost in costs if cost]
            for i, cost in costs:
                out[i]["offered"] += 1
                out[i]["fit"] += bool(cost)
            if not able:
                gone["orphan"] += pieces
            weight = sum(out[i]["target"] for i, _cost in able)
            if weight:
                gone["need"] += pieces * sum(out[i]["target"] * cost for i, cost in able) / weight
            room = sum(left[i] / cost for i, cost in able)
            part = min(1.0, pieces / room) if room > CLOSE else 0.0
            for i, cost in able:
                used = left[i] * part
                out[i]["extra"] += used / cost
                out[i]["load"] += used
                left[i] -= used
            gone["absorbed"] += room * part
        gone["deficit"] = max(0.0, gone["good"] - gone["absorbed"])
    for row in out:
        row["needed"] = (row["good_t"] + row["load"]) / row["target"] if row["target"] else None
    return out


def status(row, removed_machines, mode, picked=False):
    if row["removed"]:
        return "removed"
    if row["shift"] not in SHIFTS:
        return "no_shift"
    if not row["target"]:
        return "no_cycle"
    if row["extra"] > CLOSE:
        return "full" if row["needed"] >= row["ref"] - CLOSE else "absorbs"
    if picked and not row["chosen"]:
        return "unchosen"
    if row.get("offered") and not row.get("fit"):
        return "no_part"
    if row["free"] <= CLOSE:
        return "no_room"
    if not picked and mode == "others" and row["mae"] in removed_machines:
        return "same_machine"
    return "idle"


def demand_by_process(rows, demand_rows, homes):
    produced, machines = defaultdict(set), defaultdict(set)
    for row in rows:
        machines[row["mae"]].add(row["process"])
        for material in row["materials"]:
            produced[material].add(row["process"])
    totals, months = defaultdict(float), set()
    for material, month, qty in demand_rows:
        months.add(month)
        for process in produced.get(material) or machines.get(homes.get(material, ""), ()):
            totals[(process, month)] += qty
    return dict(totals), frozenset(months)


def ratio(part, whole):
    return part / whole if whole else None


def per_day(value, days):
    return value / days if days else 0.0


def goal_days(maps, process, period_days):
    goals = {day: goal_of(maps, process, day) for day in period_days} if process else {}
    return {day: goal for day, goal in goals.items() if goal > 0}


def demand_of(process, days, demand, planned):
    totals, data_months = demand
    if not data_months:
        return None, 0, ()
    qty, count, used = 0.0, 0, []
    for month in sorted(data_months):
        month_days = max(sum(1 for day in days if day[:7] == month), sum(1 for day in planned if day[:7] == month))
        if month_days:
            qty += totals.get((process, month), 0.0)
            count += month_days
            used.append(month)
    return qty, count, tuple(used)


def oee_of(rows, extra=0.0):
    target = sum(r["target"] for r in rows)
    return ratio(sum(r["good_t"] for r in rows) + extra, target)


def shift_unit(rows):
    counted = [r for r in rows if r["shift"] in SHIFTS and r["target"] and r["days"]]
    days = sum(len(r["days"]) for r in counted)
    return ratio(sum(r["capacity"] for r in counted), days)


def summary(process, group, maps, period_days, demand, mode):
    days = frozenset().union(*(r["days"] for r in group))
    count = len(days)
    planned = goal_days(maps, process, period_days)
    goal_day = sum(planned.values()) / len(planned) if planned else None
    demand_qty, demand_days, demand_months = demand_of(process, days, demand, planned)
    gone = [r for r in group if r["removed"]]
    takers = [r for r in group if r["extra"] > CLOSE]
    picked = any(r["chosen"] for r in group)
    able = [r for r in group if any(can_take(r, g, mode, picked) for g in gone)]
    removed = sum(r["good"] for r in gone)
    absorbed = sum(r["absorbed"] for r in gone)
    deficit = sum(r["deficit"] for r in gone)
    orphan = sum(r["orphan"] for r in gone)
    capacity = sum(r["capacity"] for r in group)
    after = capacity - sum(r["capacity"] for r in gone)
    unit = shift_unit(group)
    good = sum(r["good"] for r in group)
    return {
        "process": process, "pdcl": next((r["pdcl"] for r in group if r["pdcl"]), ""), "days": count,
        "rows": group, "removed_machines": frozenset(r["mae"] for r in gone), "simulating": bool(gone),
        "picked": picked,
        "good": good, "good_day": per_day(good, count), "oee": oee_of(group),
        "goal_day": goal_day, "goal_days": len(planned),
        "demand": demand_qty,
        "demand_day": per_day(demand_qty, demand_days) if demand_qty is not None and demand_days else None,
        "demand_months": demand_months,
        "capacity_day": per_day(capacity, count), "after_day": per_day(after, count),
        "removed_day": per_day(removed, count), "absorbed_day": per_day(absorbed, count),
        "deficit_day": per_day(deficit, count), "produced_after_day": per_day(good - deficit, count),
        "absorbed_share": ratio(absorbed, removed), "takers": len(takers),
        "takers_oee": oee_of(takers), "takers_needed": oee_of(takers, sum(r["load"] for r in takers)),
        "needed_all": oee_of(able, sum(r["need"] for r in gone)) if able and removed > orphan + CLOSE else None,
        "orphan_day": per_day(orphan, count),
        "shift_equivalent": ratio(per_day(deficit, count), unit) if deficit > CLOSE and unit else None,
    }


def simulate(rows, removed, mode, refs, goal_rows, period_days, demand_rows, homes, chosen=frozenset(),
             cycles=NO_CYCLES):
    planned = plan(rows, removed, mode, refs, chosen, cycles)
    demand = demand_by_process(planned, demand_rows, homes)
    maps = goal_maps(goal_rows)
    groups = defaultdict(list)
    for row in planned:
        groups[row["process"]].append(row)
    processes = [summary(process, groups[process], maps, period_days, demand, mode)
                 for process in sorted(groups, key=process_order)]
    for item in processes:
        for row in item["rows"]:
            row["status"] = status(row, item["removed_machines"], mode, item["picked"])
            row["share"] = ratio(per_day(row["good"], item["days"]), item["goal_day"])
            row["share_after"] = ratio(per_day(row["good"] + row["extra"], item["days"]), item["goal_day"])
    return processes, demand[1]

from types import MappingProxyType

from relowisa_shared import families
from relowisa_shared.parameters import DEFAULTS

from . import npk, stock_flow
from .device_tracker import Tracker

DEFAULT_POT_DAYS = 21
EMPTY_NEED = MappingProxyType({"month": 0.0, "backlog": 0.0, "gross": 0.0, "balance": 0.0, "net": 0.0})
NO_CYCLES = MappingProxyType({})


def controllers(value):
    return [c.strip().upper() for c in str(value or "").replace(";", ",").split(",") if c.strip()]


def month_key(value):
    return str(value or "").split("/")[0].zfill(2)


def pot_of(machine, params, pot, values=DEFAULTS):
    days = int(values["kanban.pot_days"])
    pot_total, source = float(pot.get("pot_total") or 0), "calendar"
    if pot_total <= 0 and params:
        pot_total, source = float(params.get("pot_total") or 0), "parameters"
        if pot_total <= 0:
            pot_total = float(params.get("default_daily_pot") or 0) * float(params.get("pot_days") or days)
    if pot_total <= 0:
        pot_total, source = float(machine["nominal_capacity_minutes"] or 0) * days, "machine"
    return pot_total, source


def pool_machine(machine, params, pot, sizes, tags, values=DEFAULTS):
    family = families.normalize(machine["family"])
    ctl = controllers(machine["mrp_controller"])
    if not family or not ctl:
        return None
    pot_total, source = pot_of(machine, params, pot, values)
    oee = (float(params.get("oee_without_setup") or 0) or float(machine["oee_base"] or 0)
           or float(values["kanban.oee_percent"]) / 100)
    return dict(machine, family=family, controllers=ctl, sizes=sizes.get(machine["id"], set()),
                tags=tags.get(machine["id"], set()), pot_total=pot_total, pot_source=source, oee=oee,
                capacity=pot_total * oee, setup=float(params.get("setup_duration") or 0), has_params=bool(params))


def pools_of(machine_list):
    pools = {}
    for m in machine_list:
        for ctl in m["controllers"]:
            pools.setdefault((m["family"], ctl), []).append(m)
    return pools


def split_candidates(candidates, pools, rule):
    in_pool, wip = [], []
    for row in candidates:
        key = (families.normalize(row["family"]), str(row["mrp_controller"] or "").strip().upper())
        if key in pools:
            (wip if not rule.is_finished(row["material"], row["description"]) else in_pool).append(dict(row, pool=key))
    return in_pool, wip


def pool_levels(pool_machines, deepest=stock_flow.MAX_LEVELS):
    per_family = stock_flow.levels_by_family(deepest)
    return max([per_family.get(stock_flow.family_of(m.get("loop_description")), deepest) for m in pool_machines]
               or [deepest])


def cycle_on(item, machine):
    return item["cycles"].get(machine["id"]) or item["cycle"]


def no_machine_reason(item):
    if item.get("by_cycle"):
        return "No machine of the pool has a cycle time for this material"
    if item["by_size"]:
        return f"No machine of the pool takes the subcategory {item['subcategory']}"
    if item["size"]:
        return f"No machine of the pool takes the nominal size {item['size']}"
    return "No machine in the pool"


def pool_items(rows, pool_machines, needs, sizes, subcategories, cycles=NO_CYCLES):
    times = [float(r["cycle_time"] or 0) for r in rows if float(r["cycle_time"] or 0) > 0]
    average_tc = sum(times) / len(times) if times else 0.0
    items = []
    for row in rows:
        got = needs.get(row["material"]) or EMPTY_NEED
        if got["gross"] <= 0:
            continue
        need = got["net"]
        size = sizes.get(row["material"])
        types = subcategories.get(row["material"], frozenset())
        by_size = [m for m in pool_machines if not m["sizes"] or size is None or size in m["sizes"]]
        fits = [m for m in by_size if npk.machine_takes(m["tags"], types)]
        own = dict(cycles.get(row["material"]) or {})
        timed = [m for m in fits if m["id"] in own] if own else fits
        cycle = float(row["cycle_time"] or 0) or (sum(own.values()) / len(own) if own else 0.0) or average_tc
        items.append(dict(row, need=need, gross=got["gross"], month=got["month"], backlog=got["backlog"],
                          balance=got["balance"], covered=need <= 0, size=size, minutes=need * cycle, fits=timed,
                          by_size=by_size, cycle=cycle, cycles=own, by_cycle=bool(fits) and not timed,
                          subcategory="/".join(sorted(types)), no_cycle=not float(row["cycle_time"] or 0) and not own))
    return items


class PoolPlanner:

    def __init__(self, key, pool_machines, device_list):
        self.key = key
        self.machines = sorted(pool_machines, key=lambda m: m["code"])
        self.load = {m["id"]: 0.0 for m in self.machines}
        self.placed_sizes = {m["id"]: set() for m in self.machines}
        self.setups = {m["id"]: 0 for m in self.machines}
        self.tracker = Tracker(device_list, key[0])
        self.placed = []
        self.assign = {}
        self.parts = {}

    def extra(self, item, m):
        if item["size"] is not None and item["size"] not in self.placed_sizes[m["id"]] and self.placed_sizes[m["id"]]:
            return m["setup"]
        return 0.0

    def score(self, item, m, minutes=None):
        minutes = item["need"] * cycle_on(item, m) if minutes is None else minutes
        use = (self.load[m["id"]] + minutes + self.extra(item, m)) / m["capacity"] if m["capacity"] > 0 else float("inf")
        return round(use, 6), 0 if m["id"] == item["machine_id"] else 1, m["code"]

    def put(self, item, m, minutes):
        if item["size"] is not None and item["size"] not in self.placed_sizes[m["id"]]:
            self.tracker.take(m["id"], item["size"])
            if self.placed_sizes[m["id"]]:
                self.setups[m["id"]] += 1
                self.load[m["id"]] += m["setup"]
            self.placed_sizes[m["id"]].add(item["size"])
        self.load[m["id"]] += minutes

    def with_device(self, item):
        if not item["fits"]:
            return item, ""
        able = [m for m in item["fits"] if self.tracker.can(m["id"], item["size"], self.placed_sizes[m["id"]])]
        if not able:
            return None, (f"No free device of the nominal size {item['size']} "
                          f"({self.tracker.total(item['size'])} devices, all on other machines)")
        return dict(item, fits=able), ""

    def split_of(self, item):
        npk_size = max(1, int(item.get("pieces_per_cart") or 1))
        left, split = item["need"], []
        for m in sorted(item["fits"], key=lambda m: (-(m["capacity"] - self.load[m["id"]] - self.extra(item, m)),
                                                     m["code"])):
            free = m["capacity"] - self.load[m["id"]] - self.extra(item, m)
            pieces = min(left, (free / cycle_on(item, m)) // npk_size * npk_size) if free > 0 else 0
            if pieces >= npk_size or (pieces > 0 and pieces >= left):
                split.append([m, pieces])
                left -= pieces
            if left <= 0:
                break
        if left > 0 and split:
            rest = min(item["fits"], key=lambda m: self.score(item, m, left * cycle_on(item, m)))
            same = next((p for p in split if p[0]["id"] == rest["id"]), None)
            if same:
                same[1] += left
            else:
                split.append([rest, left])
        return split

    def place(self, item):
        item, reason = self.with_device(item)
        if item is None:
            return reason
        if not item["fits"]:
            self.placed.append(dict(item, machine=None, parts=[], reason=no_machine_reason(item)))
            return ""
        best = min(item["fits"], key=lambda m: self.score(item, m))
        split = []
        if self.score(item, best)[0] > 1.0 and len(item["fits"]) > 1 and item["cycle"] > 0:
            split = self.split_of(item)
        if len(split) > 1:
            split.sort(key=lambda p: (-p[1], p[0]["code"]))
            for m, pieces in split:
                self.put(item, m, pieces * cycle_on(item, m))
            shares = [dict(machine=m, share=pieces / item["need"], need=pieces, minutes=pieces * cycle_on(item, m))
                      for m, pieces in split]
            best = split[0][0]
        else:
            minutes = item["need"] * cycle_on(item, best)
            self.put(item, best, minutes)
            shares = [dict(machine=best, share=1.0, need=item["need"], minutes=minutes)]
        self.record(dict(item, minutes=sum(p["minutes"] for p in shares)), best, shares)
        return ""

    def record(self, item, best, shares):
        self.placed.append(dict(item, machine=best, parts=shares, reason=""))
        self.assign[item["material"]] = (best["id"], best["loop_num"])
        self.parts[item["material"]] = [(p["machine"]["id"], p["machine"]["loop_num"], round(p["share"], 6))
                                        for p in shares]

    def keep_covered(self, item):
        if not item["fits"]:
            self.placed.append(dict(item, machine=None, parts=[], reason=no_machine_reason(item)))
            return

        def keep(m):
            same_size = item["size"] is None or item["size"] in self.placed_sizes[m["id"]]
            use = self.load[m["id"]] / m["capacity"] if m["capacity"] > 0 else float("inf")
            return 0 if m["id"] == item["machine_id"] else 1, 0 if same_size else 1, round(use, 6), m["code"]

        best = min(item["fits"], key=keep)
        self.record(item, best, [dict(machine=best, share=1.0, need=0.0, minutes=0.0)])

    def plan(self, items):
        covered = sorted((r for r in items if r["covered"]), key=lambda r: r["material"])
        pending = sorted((r for r in items if not r["covered"]),
                         key=lambda r: (len(r["fits"]) or 99, -r["minutes"], r["material"]))
        for item in pending:
            reason = self.place(item)
            if reason:
                self.placed.append(dict(item, machine=None, parts=[], reason=reason))
        for item in covered:
            self.keep_covered(item)
        return self.limited()

    def limited(self):
        factor = {m["id"]: (m["capacity"] / self.load[m["id"]] if self.load[m["id"]] > m["capacity"] > 0 else 1.0)
                  for m in self.machines}
        planned_load = {m["id"]: 0.0 for m in self.machines}
        for p in self.placed:
            p["planned"] = 0.0
            npk_size = max(1, int(p.get("pieces_per_cart") or 1))
            for q in p["parts"]:
                mid = q["machine"]["id"]
                q["planned"] = min(q["need"], max(q["need"] * factor[mid], min(q["need"], npk_size)))
                p["planned"] += q["planned"]
                planned_load[mid] += q["planned"] * cycle_on(p, q["machine"])
        for m in self.machines:
            setup_min = self.load[m["id"]] - sum(q["minutes"] for p in self.placed for q in p["parts"]
                                                 if q["machine"]["id"] == m["id"])
            planned_load[m["id"]] = min(m["capacity"], planned_load[m["id"]] + setup_min) if m["capacity"] > 0 else 0.0
        return planned_load

    def machine_row(self, m, planned_load):
        capacity = m["capacity"]
        return dict(code=m["code"], id=m["id"], loop=m["loop_num"], sizes=sorted(m["sizes"]), tags=sorted(m["tags"]),
                    capacity=round(capacity), pot_total=round(m["pot_total"]), pot_source=m["pot_source"], oee=m["oee"],
                    has_params=m["has_params"], load=round(planned_load[m["id"]]), setups=self.setups[m["id"]],
                    use=round(min(100.0, planned_load[m["id"]] / capacity * 100), 1) if capacity > 0 else None,
                    required=round(self.load[m["id"]] / capacity * 100, 1) if capacity > 0 else None,
                    short_minutes=round(max(0.0, self.load[m["id"]] - capacity)),
                    materials=sorted(p["material"] for p in self.placed
                                     if any(q["machine"]["id"] == m["id"] for q in p["parts"])))

    def summary(self, planned_load, wip):
        codes = {m["id"]: m["code"] for m in self.machines}
        return {
            "family": self.key[0], "controller": self.key[1], "devices": self.tracker.summary(codes),
            "short_pieces": round(sum(p["need"] - p.get("planned", 0) for p in self.placed if p["machine"]), 1),
            "machines": [self.machine_row(m, planned_load) for m in self.machines],
            "items": [item_row(p) for p in sorted(self.placed, key=lambda p: p["material"])],
            "wip": sorted(r["material"] for r in wip if r["pool"] == self.key),
        }


def item_row(p):
    machine = p["machine"]
    return dict(material=p["material"], description=p["description"], size=p["size"], need=round(p["need"], 1),
                month=round(p["month"], 1), backlog=round(p["backlog"], 1), gross=round(p["gross"], 1),
                balance=round(p["balance"], 1), net=round(p["need"], 1), covered=p["covered"],
                planned=round(p.get("planned", 0), 1), minutes=round(p["minutes"]), no_cycle=p["no_cycle"],
                machine=machine["code"] if machine else "", loop=machine["loop_num"] if machine else 0,
                reason=p["reason"], subcategory=p["subcategory"],
                parts=[dict(machine=q["machine"]["code"], id=q["machine"]["id"], loop=q["machine"]["loop_num"],
                            share=round(q["share"] * 100, 1), need=round(q["need"], 1), minutes=round(q["minutes"]),
                            planned=round(q.get("planned", 0), 1))
                       for q in p["parts"]] if len(p["parts"]) > 1 else [],
                fits=[m["code"] for m in p["fits"]])


def distribute(month, pools, in_pool, wip, inputs):
    needs, sizes, subcategories, device_list, cycles = inputs
    assign, parts, result_pools = {}, {}, []
    for key in sorted(pools):
        planner = PoolPlanner(key, pools[key], device_list)
        rows = [r for r in in_pool if r["pool"] == key]
        planned_load = planner.plan(pool_items(rows, planner.machines, needs, sizes, subcategories, cycles))
        assign.update(planner.assign)
        parts.update(planner.parts)
        result_pools.append(planner.summary(planned_load, wip))
    return {"month": month, "pools": result_pools, "assign": assign, "parts": parts,
            "wip": sorted(r["material"] for r in wip), "pooled": sorted(r["material"] for r in in_pool + wip)}


def unchanged(result, current):
    wanted = {m: tuple(v) for m, v in result.get("assign", {}).items()}
    return all(current.get(m) == v for m, v in wanted.items()) and \
        not any(current.get(m, (0, 0)) != (0, 0) for m in result.get("pooled", []) if m not in wanted)


def summary_json(result):
    return dict(result, assign={m: list(v) for m, v in result["assign"].items()},
                parts={m: [list(p) for p in v] for m, v in result.get("parts", {}).items()})


def split_rows(rows):
    out = {}
    for material, machine_id, loop_num, share in rows:
        out.setdefault(material, []).append((int(machine_id), int(loop_num or 0), float(share or 0)))
    return {m: v for m, v in out.items() if len(v) > 1}


def with_splits(base, parts, extra_rows, codes, target):
    machine_id, loop_num = target
    if not parts:
        return [dict(m, split_share=1.0) for m in base]
    wanted = {m: [p for p in v if (p[0] == machine_id if machine_id is not None else p[1] == loop_num)]
              for m, v in parts.items()}
    wanted = {m: v for m, v in wanted.items() if v}
    rows = {m["material"]: m for m in base}
    for m in extra_rows:
        rows[m["material"]] = m
    out = []
    for code in sorted(rows):
        row = rows[code]
        if code not in parts:
            out.append(dict(row, split_share=1.0))
            continue
        for mid, loop, share in wanted.get(code, []):
            out.append(dict(row, machine_id=mid, loop_num=loop, machine_code=codes.get(mid, ""), split_share=share))
    return out


def missing_split_codes(base, parts, target):
    machine_id, loop_num = target
    present = {m["material"] for m in base}
    wanted = [m for m, v in parts.items()
              if any((p[0] == machine_id if machine_id is not None else p[1] == loop_num) for p in v)]
    return [m for m in wanted if m not in present]

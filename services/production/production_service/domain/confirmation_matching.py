from collections import defaultdict

from .indicator_measures import as_float, narrow


def spread(total, weights):
    wsum = sum(weights) or 0
    shares = [total * w / wsum for w in weights] if wsum else [total / len(weights)] * len(weights)
    if float(total).is_integer():
        base = [int(x) for x in shares]
        order = sorted(range(len(shares)), key=lambda i: shares[i] - base[i], reverse=True)
        for i in order[:int(total) - sum(base)]:
            base[i] += 1
        return [float(x) for x in base]
    return shares


def production_maps(facts, history_parts, history_lines):
    by_day, overall = defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(float))
    info = {}
    for f in facts:
        info.setdefault(f["mae"], (f["pdcl"], f["process"]))
        for pn, good, _nc in f["items"]:
            by_day[(f["day"], pn.upper())][f["mae"]] += good
            overall[pn.upper()][f["mae"]] += good
    for mae, pn, good in history_parts:
        overall[pn.upper()][mae] += good or 0
    for mae, pdcl, process in history_lines:
        info.setdefault(mae, (pdcl or "", process or ""))
    return by_day, overall, info


def assign_machines(grouped, by_day, overall, registered, info):
    rows, left_out = [], 0.0
    for day, pn, qty in grouped:
        weights = dict(by_day.get((day, pn), {}))
        if not weights and overall.get(pn):
            top = max(overall[pn].items(), key=lambda kv: kv[1])[0]
            weights = {top: 1.0}
        if not weights and pn in registered:
            weights = {registered[pn]: 1.0}
        if not weights:
            left_out += qty
            continue
        machines = sorted(weights)
        for machine, share in zip(machines, spread(qty, [weights[m] for m in machines])):
            if share:
                pdcl, process = info.get(machine, ("", ""))
                rows.append((machine, day, pn, share, pdcl, process))
    return rows, left_out


def compare(facts, sap_rows, links):
    info = {f["mae"]: (f["pdcl"], f["process"]) for f in facts}
    oee_qty = defaultdict(float)
    for f in facts:
        for pn, good, _nc in f["items"]:
            oee_qty[(f["mae"], f["day"], pn.upper())] += good
    sap = defaultdict(float)
    meta = {}
    for r in sap_rows:
        sap[(r["mae"], r["day"], r["pn"])] += as_float(r["qty"])
        meta[r["mae"]] = (r["pdcl"] or "", r["process"] or "")
    for mae, (process, line) in links.items():
        if mae in meta:
            meta[mae] = (line, process)
    every = []
    for cell in set(oee_qty) | set(sap):
        mae, day, pn = cell
        pdcl, process = info.get(mae) or meta.get(mae) or ("", "")
        recorded, confirmed = oee_qty.get(cell, 0.0), sap.get(cell, 0.0)
        every.append({"mae": mae, "day": day, "pn": pn, "pdcl": pdcl, "process": process, "oee": recorded,
                      "sap": confirmed, "diff": confirmed - recorded})
    return every


def report(every, pdcl, mae, allowed):
    if allowed is not None:
        every = [r for r in every if allowed(r)]
    choices, pdcl, _process, mae = narrow(every, pdcl, (), mae)
    rows = [r for r in every if (not pdcl or r["pdcl"] in pdcl) and (not mae or r["mae"] in mae)]
    rows.sort(key=lambda r: (-abs(r["diff"]), r["day"], r["mae"]))
    return rows, choices["pdcl"], choices["mae"], pdcl, mae


def top_parts(rows, limit=15):
    by_pn = {}
    for r in rows:
        e = by_pn.setdefault(r["pn"], [0.0, 0.0])
        e[0] += r["sap"]
        e[1] += r["oee"]
    return sorted(by_pn.items(), key=lambda kv: -abs(kv[1][0] - kv[1][1]))[:limit]

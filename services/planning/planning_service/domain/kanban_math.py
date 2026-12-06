import bisect
import math
import statistics

from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.platform import CLASS_DEFINE, CLASS_EXOTIC, CLASS_NO_DEMAND, CLASS_RUNNER

RUNNER_SHARE_PERCENT = 3
DEFINE_SHARE_PERCENT = 1
DEFAULT_PARETO_PERCENT = 80
MIN_HISTORY_DAYS = 10
MAX_PROXY_DEVIATION = 30.0
RULES = ("pareto", "share")
RT_KEYS = ("rt1", "rt2", "rt3", "rt4", "rt5", "rt6")


def proposed_params(values=DEFAULTS):
    found = {key: float(values[f"kanban.new_{key}"]) for key in RT_KEYS}
    return dict(found, oee_without_setup=float(values["kanban.oee_percent"]) / 100, max_pull=0)


def proposed_times(values=DEFAULTS):
    return {key: float(values[f"kanban.new_{key}"]) for key in RT_KEYS}


def pareto_limits(values):
    return float(values["kanban.pareto_low"]), float(values["kanban.pareto_high"])


PARETO_LIMITS = pareto_limits(DEFAULTS)


def on_machine(material, cycles):
    own = (cycles.get(material.get("material")) or {}).get(material.get("machine_id"))
    return dict(material, cycle_time=own) if own else material


def runner_rule(rule, pareto, share, limits=PARETO_LIMITS):
    rule = rule if rule in RULES else "pareto"
    try:
        pareto = min(float(limits[1]), max(float(limits[0]), float(pareto)))
    except (TypeError, ValueError):
        pareto = DEFAULT_PARETO_PERCENT
    try:
        share = max(0.0, float(share))
    except (TypeError, ValueError):
        share = RUNNER_SHARE_PERCENT
    return {"rule": rule, "pareto_percent": pareto, "share_percent": share}


def classify(materials, field, rule, with_define=False, define_share=DEFINE_SHARE_PERCENT):
    demand = {id(m): float(m.get(field) or 0) for m in materials}
    total = sum(demand.values())
    for m in materials:
        m["share_percent"] = demand[id(m)] / total * 100 if total > 0 else 0
        m["kanban_class"] = CLASS_NO_DEMAND if demand[id(m)] == 0 else CLASS_EXOTIC
        m["pot_share_percent"] = 0.0
    active = [m for m in materials if demand[id(m)] > 0]
    weight = {id(m): demand[id(m)] * float(m.get("cycle_time") or 0) for m in active}
    if not any(weight.values()):
        weight = {id(m): demand[id(m)] for m in active}
    total_weight = sum(weight.values())
    for m in active:
        m["pot_share_percent"] = weight[id(m)] / total_weight * 100 if total_weight else 0
    if rule["rule"] == "pareto" and total_weight > 0:
        cumulative = 0.0
        for m in sorted(active, key=lambda x: (-weight[id(x)], x.get("material", ""))):
            if cumulative < rule["pareto_percent"] - 1e-9:
                m["kanban_class"] = CLASS_RUNNER
            cumulative += m["pot_share_percent"]
    else:
        for m in active:
            if m["share_percent"] >= rule["share_percent"]:
                m["kanban_class"] = CLASS_RUNNER
            elif with_define and m["share_percent"] >= define_share:
                m["kanban_class"] = CLASS_DEFINE
    for m in active:
        if m["kanban_class"] != CLASS_EXOTIC and demand[id(m)] < float(m.get("pieces_per_cart") or 1):
            m["kanban_class"] = CLASS_EXOTIC
            m["below_npk"] = True
    return materials


def weighted_average_tc(materials):
    total = 0.0
    for material in materials:
        if material.get("kanban_class") == CLASS_NO_DEMAND:
            material["weighted_tc"] = 0
            continue
        weighted = float(material.get("cycle_time") or 0) * (material.get("share_percent", 0) / 100)
        material["weighted_tc"] = weighted
        total += weighted
    return total


def capacity_usage(materials, field, capacity, params_list):
    effective = float(capacity.get("effective_pot_total") or 0)
    minutes, lots = 0.0, 0
    for m in materials:
        demand = float(m.get(field) or 0)
        if demand <= 0 or m.get("kanban_class") == CLASS_NO_DEMAND:
            continue
        minutes += demand * float(m.get("cycle_time") or 0)
        lot = float(m.get("lot_size") or 0) or demand
        lots += max(1, math.ceil(demand / lot))
    durations = [float(p.get("setup_duration") or 0) for p in params_list if p]
    setup = max(0, lots - 1) * (sum(durations) / len(durations) if durations else 0)
    use = (minutes + setup) / effective * 100 if effective > 0 else 0.0
    return {"required_percent": round(use, 1), "percent": round(min(100.0, use), 1), "limited": use > 100.0,
            "factor": 1.0 if use <= 100.0 else 100.0 / use, "production_min": round(minutes, 1),
            "setup_min": round(setup, 1), "effective_min": round(effective, 1)}


def split_demand(materials, field):
    for m in materials:
        share = float(m.get("split_share", 1.0) or 0)
        if share >= 1.0:
            continue
        for key in (field, "month_demand", "backlog", "net_demand"):
            if m.get(key) is not None:
                m[key] = float(m.get(key) or 0) * share


def machine_shares(materials):
    totals = {}
    for m in materials:
        key = m.get("machine_id", 0)
        totals[key] = totals.get(key, 0.0) + float(m.get("month_demand") or 0) + float(m.get("backlog") or 0)
    for m in materials:
        total = totals.get(m.get("machine_id", 0), 0.0)
        own = float(m.get("month_demand") or 0) + float(m.get("backlog") or 0)
        m["machine_share"] = own / total if total > 0 else 0.0


def rt_loop(material, params, npk):
    try:
        rt5 = params.get("rt5", 0) + max(npk - 1, 0) * float(material.get("cycle_time") or 0)
        total = (params.get("rt1", 0) + params.get("rt2", 0) + params.get("rt3", 0)
                 + params.get("rt4", 0) + rt5 + params.get("rt6", 0))
        return max(0, total)
    except (TypeError, ValueError):
        return 0


def lot_coverage(lot_size, npk):
    if not lot_size or lot_size <= 0 or npk <= 0:
        return 0.0
    return max(0.0, math.ceil(round(lot_size / npk, 9)) - 1.0)


def withdrawal_coverage(re, lo, wa, npk):
    if wa <= 0 or npk <= 0:
        return 0.0
    wi = max(0.0, wa / npk - re - lo)
    if wi > 0 and re + wi < wa / npk - 1e-9:
        wi = float(math.ceil(round(wi, 9)))
    return wi


def demand_deviations(material, evaluation_month):
    try:
        month = int(evaluation_month)
    except (TypeError, ValueError):
        return 0, 0
    history = [float(material[f"demand_{m:02d}"]) for m in range(1, month)
               if material.get(f"demand_{m:02d}") is not None]
    if len(history) < 2:
        return 0, 0
    planned = statistics.mean(history)
    if planned == 0:
        return 0, 0
    deviations = [(d - planned) / planned * 100 for d in history]
    return max(0, max(deviations)), abs(min(0, min(deviations)))


def rt_loop_delta(losses, rt_loop_minutes, daily_pot):
    if not losses or daily_pot <= 0:
        return 0.0
    n = rt_loop_minutes / daily_pot
    whole = int(n)
    fraction = n - whole
    if whole >= len(losses):
        worst = sum(losses)
    else:
        worst = max(sum(losses[i:i + whole]) for i in range(len(losses) - whole + 1)) if whole else 0.0
    return daily_pot * (worst + fraction * max(losses))


def losses_of(rows, daily_pot, minimum=MIN_HISTORY_DAYS):
    if len(rows) < minimum:
        return None
    return [min(1.0, max(0.0, (1 - (r["g"] or 0) / r["t"]) - (r["s"] or 0) / daily_pot)) for r in reversed(rows)]


def safety(inputs, params, losses, most_deviation=MAX_PROXY_DEVIATION):
    rt, takt_time, npk, re, wa, daily_pot, deviation_history = inputs
    try:
        if takt_time <= 0 or npk <= 0:
            return 0.0, 0.0, 0.0, "none"
        if losses:
            delta, basis = rt_loop_delta(losses, rt, daily_pot), "history"
        else:
            delta, basis = rt * (1 - (params.get("oee_without_setup") or 0)), "average"
        sa1 = delta / (takt_time * npk)
        deviation = float(params.get("demand_fluctuation") or 0)
        if deviation <= 0:
            deviation = float(params.get("flexible_agreement_pct") or 0) or min(most_deviation, deviation_history)
        sa2 = deviation / 100 * ((wa if wa > 0 else re * npk) / npk)
        return max(0.0, sa1), max(0.0, sa2), 0.0, basis
    except (TypeError, ValueError, ZeroDivisionError):
        return 0.0, 0.0, 0.0, "none"


def final_kanbans(re, lo, wi, sa_total, npk):
    try:
        kanbans = max(1, math.ceil(round(re + lo + wi + sa_total, 6)))
        return kanbans, kanbans * npk
    except (TypeError, ValueError, OverflowError):
        return 1, npk


def market_limits(sa, npk, total_pieces):
    try:
        minimum = max(1, math.ceil(round(sa, 6))) * npk
        return minimum, max(total_pieces, minimum)
    except (TypeError, ValueError, OverflowError):
        return npk, npk


def best_window(days, lines, prefix, rt_loop_minutes, daily_pot):
    if not days or daily_pot <= 0 or rt_loop_minutes <= 0:
        return 0.0
    per_day = [0.0] * len(days)
    for date_text, qty, _customers in lines:
        if not date_text or date_text[:7] != prefix:
            continue
        per_day[min(bisect.bisect_left(days, int(date_text[8:10])), len(days) - 1)] += qty
    window = max(1, math.ceil(rt_loop_minutes / daily_pot))
    if window >= len(days):
        return float(sum(per_day))
    running = sum(per_day[:window])
    best = running
    for i in range(window, len(days)):
        running += per_day[i] - per_day[i - window]
        best = max(best, running)
    return float(best)


def pull_amount(peak, share, rt_loop_minutes, pot, demand, factor):
    if peak <= 0 or share <= 0 or rt_loop_minutes <= 0 or demand <= 0 or pot <= 0:
        return 0.0
    window = max(1, math.ceil(rt_loop_minutes / pot))
    return min(peak * window * share * factor, demand)


def chute_max(rt2, takt_time, npk, sa1, sa2):
    if takt_time > 0 and npk > 0:
        return max(1, math.ceil(round(rt2 / (takt_time * npk) + sa1 + sa2, 6)))
    return 1


def exotic_card(npk, lot_size, demand):
    if npk >= demand and demand / npk <= 0.7:
        return demand, demand
    return npk, lot_size


def machine_pot(monthly_average, params):
    if monthly_average > 0:
        return monthly_average
    days = float(params.get("pot_days") or 0)
    return float(params.get("pot_total") or 0) / days if days > 0 else float(params.get("default_daily_pot") or 0)


def no_demand_result(base, material, stock):
    return {**base, "share_percent": 0, "monthly_demand": 0,
            "month_demand": material.get("month_demand", 0), "backlog": material.get("backlog", 0),
            "material_tc": material.get("cycle_time", 0), "weighted_tc": 0,
            "npk": material.get("pieces_per_cart", 1), "pieces_per_day": 0, "takt_time": 0,
            "rt_loop": 0, "re": 0, "lo": 0, "wi": 0, "sa1": 0, "sa2": 0, "sa3": 0, "sa_total": 0, "wa": 0,
            "kanbans": 0, "total_kanban_pieces": 0, "stock_days": 0, "market_min": 0, "market_max": 0,
            "chute_max": 0, **stock}


def stock_fields(split, pieces_per_day):
    own, wip, chain = split
    total = own + wip
    return {"stock_own": round(own), "stock_wip": round(wip), "stock_total": round(total),
            "stock_chain": [{"material": c["material"], "description": c.get("description", ""), "level": c["level"],
                             "stock": round(c["stock"]), "pieces": round(c["pieces"])} for c in chain],
            "stock_days": total / pieces_per_day if total > 0 and pieces_per_day > 0 else 0}


def loop_report(loop_num, month, data, oee_values):
    results, capacity = data["results"], data["capacity"]
    with_demand = [r for r in results if r["classification"] != CLASS_NO_DEMAND]
    with_takt = [r for r in with_demand if r["takt_time"] > 0]

    def count(label):
        return sum(1 for r in results if r["classification"] == label)

    def average(key):
        return sum(r[key] for r in with_takt) / len(with_takt) if with_takt else 0

    usage = data.get("usage") or {"percent": 0, "required_percent": 0, "limited": False}
    return {
        "loop": loop_num, "evaluation_month": month, "total_materials": len(results),
        "machine_count": data["machine_count"], "runners": count(CLASS_RUNNER), "exotics": count(CLASS_EXOTIC),
        "defines": count(CLASS_DEFINE), "no_demand": count(CLASS_NO_DEMAND),
        "total_kanbans": sum(r["kanbans"] for r in with_demand),
        "total_pieces": sum(r["total_kanban_pieces"] for r in with_demand),
        "weighted_tc": round(data["average_tc"], 4), "total_demand": data["total_demand"],
        "pot_total": capacity.get("pot_total", 0), "effective_pot_total": capacity.get("effective_pot_total", 0),
        "avg_daily_pot": round(capacity.get("avg_daily_pot", 0), 2),
        "avg_daily_effective_pot": round(capacity.get("avg_daily_effective_pot", 0), 2),
        "pot_days": capacity.get("pot_days", 0), "avg_takt_time": round(average("takt_time"), 2),
        "avg_re": round(average("re"), 2), "capacity_efficiency": round(usage["percent"], 1),
        "capacity_required": usage["required_percent"], "capacity_limited": usage["limited"],
        "setup_minutes": usage.get("setup_min", 0),
        "applied_oee": sum(oee_values) / len(oee_values) if oee_values else 0,
        "avg_pieces_per_day": round(average("pieces_per_day"), 2),
        "avg_stock_days": round(average("stock_days"), 1), "materials_with_demand": len(with_demand),
    }

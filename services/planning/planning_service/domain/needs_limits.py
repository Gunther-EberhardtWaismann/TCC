import math
from collections import defaultdict
from dataclasses import dataclass

from relowisa_shared.parameters import DEFAULTS


@dataclass(frozen=True)
class Estimate:
    months: int
    days: int
    min_days: int
    max_days: int
    share: float


def estimate_of(values=DEFAULTS):
    return Estimate(int(values["needs.estimate_months"]), int(values["needs.estimate_days"]),
                    int(values["needs.estimate_min_days"]), int(values["needs.estimate_max_days"]),
                    float(values["needs.estimate_share"]))


DEFAULT_ESTIMATE = estimate_of()


def month_text(value):
    text = str(value or "").strip()
    return f"{int(text):02d}" if text.isdigit() and 1 <= int(text) <= 12 else ""


def planning_order(month, today):
    ahead = (int(month) - today.month) % 12
    return (1, -ahead) if ahead <= 5 else (0, ahead)


def configured_months(rows, today):
    best = {}
    for row in rows:
        loop, month = row["loop_num"], month_text(row["evaluation_month"])
        if not loop or not month:
            continue
        rank = (str(row["at"] or ""), planning_order(month, today))
        if int(loop) not in best or rank > best[int(loop)][0]:
            best[int(loop)] = (rank, month)
    return {loop: month for loop, (_rank, month) in best.items()}


def loop_months(loops, configured, fallback):
    return {int(loop): configured.get(int(loop)) or fallback for loop in loops}


def grouped_months(plan):
    grouped = defaultdict(list)
    for loop, month in plan.items():
        grouped[month].append(loop)
    return sorted(((month, sorted(found)) for month, found in grouped.items()), key=lambda m: (-len(m[1]), m[0]))


def summed_limits(result_sets):
    limits = {}
    for rows in result_sets:
        for row in rows:
            low, high = row.get("market_min") or 0, row.get("market_max") or 0
            if row.get("material") and (low or high):
                before = limits.get(row["material"], (0, 0))
                limits[row["material"]] = (before[0] + low, before[1] + high)
    return limits


def limits_of(material, chain, limits):
    for candidate in [material] + list(chain):
        if candidate and candidate in limits:
            return limits[candidate]
    return None, None


def even_up(value):
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        return 0
    if number <= 0:
        return 0
    return int(2 * math.ceil(round(number / 2, 9)))


def estimate(total, page_total, rule=DEFAULT_ESTIMATE):
    total, page_total = float(total or 0), float(page_total or 0)
    if total <= 0 or page_total <= 0:
        return None
    share = total / page_total * 100
    if share < rule.share - 1e-9:
        return None
    average = total / rule.months
    daily = average / rule.days
    return {"min": even_up(daily * rule.min_days), "max": even_up(daily * rule.max_days), "share": share,
            "total": total, "average": average}


def limits_or_estimate(low, high, total, page_total, rule=DEFAULT_ESTIMATE):
    if low is not None or high is not None:
        return low, high, None
    found = estimate(total, page_total, rule)
    return (found["min"], found["max"], found) if found else (None, None, None)

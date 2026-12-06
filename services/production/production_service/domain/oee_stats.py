from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta

from relowisa_shared.parameters import DEFAULTS

SHIFTS = (1, 2, 3)


def window(today, months=DEFAULTS["oee.stats_months"]):
    year, month = today.year, today.month - int(months)
    while month < 1:
        month += 12
        year -= 1
    start = date(year, month, min(today.day, monthrange(year, month)[1]))
    return start + timedelta(days=1), today


def compile_stats(facts):
    good = defaultdict(float)
    target = defaultdict(float)
    target_days = defaultdict(set)
    shift_day = defaultdict(lambda: defaultdict(float))
    for f in facts:
        mae = str(f["mae"])
        if f["good"]:
            shift_day[mae][(f["day"], f["shift"])] += f["good"]
        if f["target"]:
            good[mae] += f["good"]
            target[mae] += f["target"]
            target_days[mae].add(f["day"])
    result = {}
    for mae in set(shift_day) | set(target):
        days = defaultdict(float)
        pull = dict.fromkeys(SHIFTS, 0.0)
        for (day, shift), pieces in shift_day[mae].items():
            days[day] += pieces
            if shift in pull:
                pull[shift] = max(pull[shift], pieces)
        pull["total"] = max(days.values()) if days else 0.0
        result[mae] = {"oee": good[mae] / target[mae] if target[mae] else None,
                       "oee_days": len(target_days[mae]), "pull": pull, "pull_days": len(days),
                       "average_day": sum(days.values()) / len(days) if days else 0.0}
    return result


def with_window(stats, first, last):
    for values in stats.values():
        values["first"], values["last"] = first.isoformat(), last.isoformat()
    return stats

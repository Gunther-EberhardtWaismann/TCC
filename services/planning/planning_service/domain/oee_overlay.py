def pull_value(pull, key):
    return float((pull or {}).get(str(key), (pull or {}).get(key, 0)) or 0)


def overlay(params, stats):
    if not params:
        return params
    out = dict(params)
    out["oee_source"] = "base"
    if not stats:
        return out
    out["stats_first"], out["stats_last"] = stats.get("first"), stats.get("last")
    if stats.get("oee") is not None:
        out["oee_without_setup"], out["oee_source"], out["oee_days"] = stats["oee"], "history", stats.get("oee_days")
    pull = stats.get("pull") or {}
    total = pull_value(pull, "total")
    if total > 0:
        out.update(max_pull_s1=pull_value(pull, 1), max_pull_s2=pull_value(pull, 2), max_pull_s3=pull_value(pull, 3),
                   max_pull_total=total, pull_days=stats.get("pull_days"),
                   pull_average_day=stats.get("average_day"))
    return out


def compiled(stats, machine, current=None, fallback=None):
    current = current or {}
    oee = stats.get("oee") if stats else None
    if oee is None:
        oee = current.get("oee_without_setup") or machine.get("oee_base") or fallback
    total = pull_value(stats.get("pull"), "total") if stats else 0.0
    return {"oee_without_setup": oee, "max_pull": total if total > 0 else float(current.get("max_pull") or 0)}

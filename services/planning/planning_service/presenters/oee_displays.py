from ..domain.oee_overlay import pull_value


def display_of(machine, stats, base, actor, rule=(0.0, 0)):
    fallback, months = rule
    item = {"oee": "—", "p1": "—", "p2": "—", "p3": "—", "pt": "—"}
    if stats and stats.get("oee") is not None:
        item["oee"] = actor.number(stats["oee"] * 100, 1) + " %"
        item["note"] = actor.t("Compiled from the OEE data of {first} to {last}: {n} days with production.",
                               first=stats.get("first"), last=stats.get("last"), n=stats.get("oee_days"))
    else:
        item["oee"] = actor.number((base.get(machine["id"]) or fallback) * 100, 1) + " %"
        item["note"] = actor.t("No OEE data of this machine in the last {months} months: the base OEE of the machine "
                               "is used and there is no maximum pull.", months=months)
    pull = (stats or {}).get("pull") or {}
    if pull_value(pull, "total") > 0:
        item.update(p1=actor.number(pull_value(pull, 1), 0), p2=actor.number(pull_value(pull, 2), 0),
                    p3=actor.number(pull_value(pull, 3), 0), pt=actor.number(pull_value(pull, "total"), 0))
    return item


def displays(machines, stats, base, actor, rule=(0.0, 0)):
    return {m["id"]: display_of(m, stats.get(str(m["code"])), base, actor, rule) for m in machines}

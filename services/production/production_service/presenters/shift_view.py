from datetime import date
from types import MappingProxyType
from urllib.parse import urlencode

from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.web import charts
from relowisa_shared.web.template_kit import I18nView

from ..domain import shift_simulation as simulation
from ..domain.oee_sheet import SHIFT_NAMES
from .oee_format import pct, toner

PATH = "/indicators/shifts"
SERIES = ((3, 2), (1, 0), (2, 6), (0, 5))
ABSORBED_SLOT = 3
REMOVED_SLOT = 7
STATUS = MappingProxyType({
    "removed": ("Removed", "negative"), "absorbs": ("Absorbs", "info"), "full": ("At the limit", "warning"),
    "no_room": ("No slack", "neutral"), "no_cycle": ("No cycle time", "neutral"),
    "same_machine": ("Same machine", "neutral"), "no_shift": ("No shift", "neutral"),
    "unchosen": ("Not ticked", "neutral"), "no_part": ("Does not make the part", "neutral"), "idle": ("—", "neutral"),
})
MODE_NAMES = (("others", "Other machines of the process"), ("all", "Every shift of the process"))


def whole(value):
    return I18nView.fmt_num(value, 0)


def shift_name(shift):
    return SHIFT_NAMES.get(shift, "No shift")


def month_label(month):
    return f"{I18nView.month_name(int(month[5:7]))} {month[:4]}"


def month_short(month):
    return I18nView.month_year(date.fromisoformat(month + "-01"))


def arrow(before, after, fmt):
    return f"{fmt(before)} → {fmt(after)}"


def per_day(value, days):
    return simulation.per_day(value, days)


def coverage_hint(capacity, after, wanted, simulating, of_demand):
    if not wanted:
        return ""
    share = arrow(capacity / wanted, after / wanted, pct) if simulating else pct(capacity / wanted)
    return f"Capacity covers {share} of the demand" if of_demand else f"Capacity covers {share} of the goal"


def coverage_tone(capacity, wanted):
    if not wanted:
        return "info"
    return "positive" if capacity >= wanted else "negative"


def goal_kpi(p):
    after = p["after_day"] if p["simulating"] else p["capacity_day"]
    if not p["goal_day"]:
        return {"label": "Goal per day", "value": "—", "hint": "No goal in the period", "tone": ""}
    return {"label": "Goal per day", "value": whole(p["goal_day"]),
            "hint": coverage_hint(p["capacity_day"], after, p["goal_day"], p["simulating"], False),
            "tone": coverage_tone(after, p["goal_day"])}


def demand_kpi(p):
    after = p["after_day"] if p["simulating"] else p["capacity_day"]
    if p["demand_day"] is None:
        return {"label": "Demand per day (SAP)", "value": "—", "hint": "No SAP demand in the period", "tone": ""}
    if not p["demand_day"]:
        return {"label": "Demand per day (SAP)", "value": "0", "hint": "No SAP demand for the parts of this process",
                "tone": ""}
    return {"label": "Demand per day (SAP)", "value": whole(p["demand_day"]),
            "hint": coverage_hint(p["capacity_day"], after, p["demand_day"], p["simulating"], True),
            "note": ", ".join(month_short(m) for m in p["demand_months"]), "tone": coverage_tone(after, p["demand_day"])}


def simulation_kpis(p):
    gone = sum(1 for r in p["rows"] if r["removed"])
    shortfall = p["deficit_day"]
    if p["shift_equivalent"]:
        short_hint = f"≈ {I18nView.fmt_num(p['shift_equivalent'], 1)} shifts of production per day"
    else:
        short_hint = "Everything is absorbed" if p["removed_day"] and shortfall <= simulation.CLOSE else ""
    if p.get("orphan_day", 0) > simulation.CLOSE:
        orphan = f"{whole(p['orphan_day'])} per day of parts no other MAE makes"
        short_hint = f"{short_hint} · {orphan}" if short_hint else orphan
    needed = p["needed_all"]
    if p["takers"]:
        takers_value = arrow(p["takers_oee"], p["takers_needed"], pct)
    else:
        takers_value = "—"
    return [
        {"label": "Pieces to move per day", "value": whole(p["removed_day"]),
         "hint": "1 shift removed" if gone == 1 else f"{gone} shifts removed", "tone": "info"},
        {"label": "Absorbed per day", "value": whole(p["absorbed_day"]),
         "hint": f"{pct(p['absorbed_share'])} of the pieces" if p["absorbed_share"] is not None else "",
         "tone": "positive" if shortfall <= simulation.CLOSE else "warning"},
        {"label": "Shortfall per day", "value": whole(shortfall), "hint": short_hint,
         "tone": "negative" if shortfall > simulation.CLOSE else "positive"},
        {"label": "OEE of the shifts that absorb", "value": takers_value,
         "hint": f"To absorb everything: {pct(needed)}" if needed is not None else "No shift can absorb",
         "tone": "negative" if needed is not None and needed > 1 else "info"},
    ]


def kpis(p, tone):
    capacity = (arrow(p["capacity_day"], p["after_day"], whole) if p["simulating"] else whole(p["capacity_day"]))
    good = (arrow(p["good_day"], p["produced_after_day"], whole) if p["simulating"] else whole(p["good_day"]))
    found = [
        {"label": "Good pieces per day", "value": good, "hint": "Average per production day", "tone": "info"},
        {"label": "OEE of the process", "value": pct(p["oee"]), "hint": "All machines and shifts of the process",
         "tone": tone(p["oee"])},
        goal_kpi(p), demand_kpi(p),
        {"label": "Capacity per day", "value": capacity, "hint": "At the OEE limit, in the hours already worked",
         "tone": "info"},
    ]
    if p["simulating"]:
        found.extend(simulation_kpis(p))
    return found


def bullet(row):
    if row["oee"] is None:
        return None
    now = max(0.0, min(1.0, row["oee"]))
    after = max(now, min(1.0, row["needed"] or 0.0)) if row["extra"] > simulation.CLOSE else now
    return {"now": round(now * 100, 1), "add": round((after - now) * 100, 1), "ref": round(min(1.0, row["ref"]) * 100, 1)}


def change_of(row, days):
    if row["removed"]:
        return "−" + whole(per_day(row["good"], days)), "num-neg"
    if row["extra"] > simulation.CLOSE:
        return "+" + whole(per_day(row["extra"], days)), "num-pos"
    return "—", ""


def share_text(row):
    if row["share"] is None:
        return "—"
    if row["extra"] > simulation.CLOSE and row["share_after"] is not None:
        return f"{pct(row['share'])} →\u00a0{pct(row['share_after'])}"
    return pct(row["share"])


def days_text(count):
    return "1 day" if count == 1 else f"{count} days"


def row_view(row, days, tone, index):
    label, css = STATUS[row["status"]]
    change, change_css = change_of(row, days)
    return {"mae": row["mae"], "shift": shift_name(row["shift"]), "key": f"{row['mae']}:{row['shift']}",
            "id": f"shs-rm-{index}", "removable": row["shift"] in simulation.SHIFTS, "removed": row["removed"],
            "take_id": f"shs-tk-{index}", "choosable": simulation.eligible(row), "chosen": row["chosen"],
            "days": len(row["days"]), "days_text": days_text(len(row["days"])),
            "good_day": whole(per_day(row["good"], days)),
            "share": share_text(row),
            "oee": pct(row["oee"]), "oee_tone": tone(row["oee"]), "ref": pct(row["ref"]),
            "free_day": whole(per_day(row["free"], days)) if row["target"] else "—",
            "change": change, "change_css": change_css,
            "needed": pct(row["needed"]) if row["target"] and not row["removed"] else "—",
            "status": label, "status_css": css, "bar": bullet(row)}


def chart(p, height=240):
    t = I18nView.t
    days = p["days"]
    machines = []
    for row in p["rows"]:
        if row["mae"] not in machines:
            machines.append(row["mae"])
    stacks, legend = [], []
    for shift, slot in SERIES:
        values = [sum(per_day(r["good"], days) for r in p["rows"]
                      if r["mae"] == mae and r["shift"] == shift and not r["removed"]) for mae in machines]
        if any(values):
            stacks.append((t(shift_name(shift)), values, slot))
            legend.append((shift_name(shift), slot))
    absorbed = [sum(per_day(r["extra"], days) for r in p["rows"] if r["mae"] == mae) for mae in machines]
    if any(absorbed):
        stacks.append((t("Absorbed"), absorbed, ABSORBED_SLOT))
        legend.append(("Absorbed", ABSORBED_SLOT))
    removed = [sum(per_day(r["good"], days) for r in p["rows"] if r["mae"] == mae and r["removed"]) for mae in machines]
    side = None
    if any(removed):
        side = (t("Removed"), removed, REMOVED_SLOT)
        legend.append(("Removed", REMOVED_SLOT))
    if not machines or (not stacks and not side):
        return "", []
    svg = charts.stacked_svg(machines, stacks, side=side, height=height, fmt=whole, y_title=t("Pieces per day"),
                             total_name=t("Total"), inside=True)
    return svg, legend


def process_view(p, tone, number):
    svg, legend = chart(p)
    days = "1 production day" if p["days"] == 1 else f"{p['days']} production days"
    return {"name": p["process"] or "—", "anchor": f"shs-p-{number}", "pdcl": p["pdcl"], "days_text": days,
            "simulating": p["simulating"], "kpis": kpis(p, tone), "chart": svg, "legend": legend,
            "goal": bool(p["goal_day"])}


def period_hint(defaults, count):
    if defaults[0] == defaults[1]:
        return f"Without a choice: {month_label(defaults[0])}, the last complete month."
    return (f"Without a choice: {month_label(defaults[0])} to {month_label(defaults[1])}, the {count} complete months "
            "before the current one.")


def keys_of(data, name, given):
    return [f"{mae}:{shift}" for mae, shift in (data[name] if given is None else given)]


def link(data, removed=None, taken=None):
    items = [("from", data["first"]), ("to", data["last"])]
    items += [("pdcl", v) for v in data["sel_pdcl"]] + [("process", v) for v in data["sel_process"]]
    if data["mode"] != simulation.MODES[0]:
        items.append(("absorb", data["mode"]))
    if data["oee"]:
        items.append(("oee", data["oee"]))
    items += [("remove", key) for key in keys_of(data, "removed", removed)]
    items += [("take", key) for key in keys_of(data, "taken", taken)]
    return PATH + "?" + urlencode(items)


def page_context(data, views, values=DEFAULTS):
    tone = toner(values)
    processes, index = [], 0
    for number, p in enumerate(data["processes"], start=1):
        view = process_view(p, tone, number)
        rows = []
        for row in p["rows"]:
            index += 1
            rows.append(row_view(row, p["days"], tone, index))
        view["rows"] = rows
        processes.append(view)
    defaults = data["defaults"]
    return {"views": views, "view": "shifts", "months": [(m, month_label(m)) for m in data["months"]],
            "first": data["first"], "last": data["last"], "choices": data["choices"], "sel_pdcl": data["sel_pdcl"],
            "sel_process": data["sel_process"], "mode": data["mode"], "modes": MODE_NAMES, "oee": data["oee"],
            "oee_hint": f"Empty: {pct(data['limit'])}, or the OEE goal of the machine when it is higher.",
            "processes": processes,
            "removed": [(mae, shift_name(shift)) for mae, shift in data["removed"]],
            "taken": [(mae, shift_name(shift)) for mae, shift in data["taken"]],
            "period_hint": period_hint(defaults, data["count"]),
            "clear_simulation": link(data, (), ()), "clear_filters": PATH, "has_data": bool(processes)}

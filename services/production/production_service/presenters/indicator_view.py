from collections import defaultdict
from datetime import date
from urllib.parse import urlencode

from relowisa_shared.i18n import MONTHS_ABBR
from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.web import charts
from relowisa_shared.web.template_kit import I18nView

from ..domain import indicator_measures as measures
from .oee_format import num, pct

SHIFT_SERIES = ((3, "3rd shift", 2), (1, "1st shift", 0), (2, "2nd shift", 6), (0, "No shift", 5))
PROCESS_SLOTS = (0, 2, 6, 3, 4, 5)
SLOT_COUNT = len(PROCESS_SLOTS)
NC_SLOT = 1
FILTER_KEYS = (("pdcl", "sel_pdcl"), ("process", "sel_process"), ("mae", "sel_mae"))
TV_PATH = "/indicators/tv"
TV_TIMING = (("every", "tv.poll_seconds", 1000), ("renew", "tv.renew_minutes", 60000),
             ("offline", "tv.offline_seconds", 1000), ("relogin", "tv.relogin_minutes", 60000),
             ("idle", "tv.idle_seconds", 1000))


def whole(value):
    return I18nView.fmt_num(value, 0)


def day_title(text):
    day = date.fromisoformat(text)
    return f"{I18nView.weekday_abbr(day)}, {I18nView.fmt_date(day)}"


def month_label(month):
    return MONTHS_ABBR[I18nView.current()][int(month[5:]) - 1]


def process_limit(values=DEFAULTS):
    return max(2, min(SLOT_COUNT, int(values["oee.process_limit"])))


def process_colors(facts, limit=SLOT_COUNT):
    processes = measures.process_names(facts)
    if not 1 < len(processes) <= limit:
        return {}
    return {p: PROCESS_SLOTS[i] for i, p in enumerate(processes)}


def tv_timing(values=DEFAULTS):
    return {name: int(values[key]) * unit for name, key, unit in TV_TIMING}


def oee_dial(name, oee, meta, field=(), total=False, slot=None):
    t = I18nView.t
    note = ""
    if oee is not None and meta:
        gap = (oee - meta) * 100
        side = "above" if round(gap, 1) >= 0 else "below"
        note = I18nView.translate(f"{I18nView.fmt_num(abs(gap), 1)} points {side} the goal")
    rows = [(t("OEE"), pct(oee), None), (t("OEE goal"), pct(meta) if meta else "—", None)]
    return {"name": name, "total": total, "slot": slot,
            "svg": charts.dial_svg(oee, meta, pct, name, rows, note, field)}


def total_name(process):
    total = I18nView.t("Total")
    return total if process == "—" else f"{total} · {process}"


def oee_dials(facts, metas, colors=None):
    colors = colors or {}
    processes = measures.process_names(facts)
    several = len(processes) > 1
    dials = []
    for process in processes:
        group = [f for f in facts if measures.process_of(f) == process]
        rows, total = measures.machine_oee(group, metas)
        if several or len(rows) > 1:
            field = (("process", process),) if several and process != "—" else ()
            dials.append(oee_dial(total_name(process), total["oee"], total["meta"], field, True, colors.get(process)))
        dials.extend(oee_dial(r["mae"], r["oee"], r["meta"], (("mae", r["mae"]),)) for r in rows)
    return dials


def today_index(data):
    days = data["chart_days"]
    return days.index(data["today"]) if data.get("today") in days else None


def process_charts(data, processes, height=320, limit=SLOT_COUNT):
    t = I18nView.t
    days = data["chart_days"]
    colors = {p: PROCESS_SLOTS[i] for i, p in enumerate(processes)}
    per = measures.by_day_process(data["chart_facts"], days)
    goals = data.get("process_goals") or {}
    empty = [0.0] * len(days)
    series = [(p, per.get(p, {}).get("good", empty), per.get(p, {}).get("nc", empty),
               [goals.get(p, {}).get(d, 0.0) for d in days], colors[p]) for p in processes]
    combo = charts.grouped_svg(
        [str(int(d[8:])) for d in days], series, side_slot=NC_SLOT, height=height, fmt=whole,
        titles=[day_title(d) for d in days],
        cat_f=[[("day", int(d[8:]))] for d in days], y_title=t("Pieces"),
        names=(t("Non-conforming"), t("Goal"), t("of the goal")), today=today_index(data))
    summary = data.get("process_summary") or {}
    good = data.get("process_good") or {}
    gauges = [{"name": p, "slot": colors[p],
               "svg": charts.pieces_dial_svg(good.get(p, 0.0), *summary.get(p, (0.0, 0.0)), fmt=whole)}
              for p in processes]
    return {"combo": combo, "per_process": True, "process_legend": [(p, colors[p]) for p in processes],
            "goal_lines": [(p, colors[p]) for p in processes if any(goals.get(p, {}).values())],
            "process_gauges": gauges, "process_count": len(processes), "process_limit": limit,
            "shift_legend": [], "goal_line": False, "gauge": ""}


def daily_charts(data, height=320, limit=SLOT_COUNT):
    processes = measures.process_names(data["chart_facts"])
    if 1 < len(processes) <= limit:
        return process_charts(data, processes, height, limit)
    t = I18nView.t
    days, goals = data["chart_days"], data["chart_goals"]
    rows = measures.by_day(data["chart_facts"], days)
    per_shift = measures.by_day_shift(data["chart_facts"], days)
    shown = [(shift, name, slot) for shift, name, slot in SHIFT_SERIES if any(per_shift.get(shift, ()))]
    of_goal = t("of the goal")
    combo = charts.stacked_svg(
        [str(int(d[8:])) for d in days], [(t(name), per_shift[shift], slot) for shift, name, slot in shown],
        side=(t("Non-conforming"), [r["nc"] for r in rows], 1), line=(t("Goal"), [goals.get(d, 0.0) for d in days]),
        height=height, fmt=whole, titles=[day_title(d) for d in days], cat_f=[[("day", int(d[8:]))] for d in days],
        y_title=t("Pieces"), total_name=t("Good pieces"), today=today_index(data),
        notes=[(f"{r['good'] / goals[d] * 100:.0f}% " + of_goal) if goals.get(d) else "" for r, d in zip(rows, days)],
        share=(t("Share of the day goal"), t("Day goal"), t("No goal for this day.")), inside=True)
    return {"combo": combo, "shift_legend": [(t(name), slot) for _shift, name, slot in shown],
            "goal_line": any(goals.get(d) for d in days), "per_process": False, "process_count": len(processes),
            "process_limit": limit,
            "gauge": charts.pieces_dial_svg(data["t"]["good"], data["goal_until"], data["goal_total"], fmt=whole)}


def setup_charts(data, height=420):
    t = I18nView.t
    span_rows = measures.setup_report(data["facts"], data["days"])
    days = data["chart_days"]
    rows = measures.setup_report(data["chart_facts"], days)
    total_setups = sum(r["setups"] for r in span_rows)
    total_setup = sum(r["setup"] for r in span_rows)
    average = t("Average setup time (min)")
    combo = charts.combo_svg(
        [d[8:] + "/" + d[5:7] for d in days],
        [(t("Setup total (min)"), [r["setup"] for r in rows], 0),
         (t("Total setups"), [float(r["setups"]) for r in rows], 1)],
        (average, [r["avg"] for r in rows]), line_name=average, fmt=whole, height=height,
        titles=[day_title(d) for d in days], fmt_right=lambda v: I18nView.fmt_num(v, 1), y2_title=average,
        cat_f=[[("from", d), ("to", d)] for d in days], y_title=t("Minutes / setups"))
    return {"setup_rows": span_rows, "setups": total_setups, "setup_total": total_setup,
            "setup_avg": (total_setup / total_setups) if total_setups else 0, "combo": combo}


def monthly_charts(data, height=230):
    t = I18nView.t
    facts = data["facts"]
    month_list = sorted({f["day"][:7] for f in facts})
    chart_tot = defaultdict(lambda: {"good": 0.0, "nc": 0.0})
    for f in data["chart_facts"]:
        chart_tot[f["day"][:7]]["good"] += f["good"]
        chart_tot[f["day"][:7]]["nc"] += f["nc"]
    chart_months = sorted(chart_tot)
    combo = charts.combo_svg(
        [month_label(m) for m in chart_months],
        [(t("Good pieces"), [chart_tot[m]["good"] for m in chart_months], 0),
         (t("Non-conforming"), [chart_tot[m]["nc"] for m in chart_months], 1)],
        fmt=whole, height=height, titles=[I18nView.month_year(date.fromisoformat(m + "-01")) for m in chart_months],
        cat_f=[[("month", m)] for m in chart_months], y_title=t("Pieces"))
    keys, cells = measures.matrix_months(facts, month_list)
    return {"combo": combo, "month_list": month_list, "mlabels": [month_label(m) for m in month_list], "keys": keys,
            "mcells": cells}


def chosen(data):
    return [(name, value) for name, key in FILTER_KEYS for value in data[key]]


def tv_link(data):
    return TV_PATH + "?" + urlencode([("view", data["view"])] + chosen(data))


def indicators_link(data):
    base = "/indicators" if data["view"] == "production" else "/indicators/" + data["view"]
    items = chosen(data)
    return base + ("?" + urlencode(items) if items else "")


def dials_of(data, limit):
    colors = process_colors(data["chart_facts"], limit) if data["view"] in ("production", "assembly") else {}
    return oee_dials(data["facts"], data.get("metas") or {}, colors)


def page_context(data, views, values=DEFAULTS):
    facts = data["facts"]
    limit = process_limit(values)
    ctx = {key: data[key] for key in ("view", "month", "sel_months", "day_from", "day_to", "choices", "sel_pdcl",
                                      "sel_process", "sel_mae", "sel_days", "data_days", "t", "goal_until",
                                      "goal_total")}
    ctx.update(views=views, months=data["months"], pct=pct, num=num, has_data=bool(facts))
    slots, maes, cells, slot_totals, mae_totals, grand = measures.hour_matrix(facts)
    ctx.update(slots=slots, maes=maes, cells=cells, slot_totals=slot_totals, mae_totals=mae_totals, grand=grand,
               pn=measures.by_pn(facts))
    ctx.update(oee_dials=dials_of(data, limit))
    if data["view"] in ("production", "assembly"):
        ctx.update(daily_charts(data, limit=limit), tv_link=tv_link(data))
    elif data["view"] == "setup":
        ctx.update(setup_charts(data))
    else:
        ctx.update(monthly_charts(data))
    return ctx


def tv_context(data, views, live, values=DEFAULTS):
    facts = data["facts"]
    limit = process_limit(values)
    now = live["now"]
    ctx = {key: data[key] for key in ("view", "month", "choices", "sel_pdcl", "sel_process", "sel_mae", "t",
                                      "goal_until", "goal_total")}
    ctx.update(views=views, pct=pct, num=num, has_data=bool(facts), tv=True, tv_path=TV_PATH, stamp=live["stamp"],
               stamp_url=live["stamp_url"], zone=live["zone"], updated=now.strftime("%H:%M:%S"),
               clock=now.strftime("%H:%M"), day_label=day_title(now.date().isoformat()),
               month_label=I18nView.month_year(date.fromisoformat(data["month"] + "-01")),
               back_link=indicators_link(data), clear_link=TV_PATH + "?" + urlencode({"view": data["view"]}),
               oee_dials=dials_of(data, limit), timing=tv_timing(values))
    ctx.update(daily_charts(data, int(values["tv.chart_height"]), limit))
    return ctx


def confirmations_context(data, views):
    ctx = dict(data)
    ctx.update(views=views, view="confirmations", tipjson=charts.tip, num=num)
    return ctx

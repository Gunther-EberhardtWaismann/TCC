from datetime import date

from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.web import charts
from relowisa_shared.web.template_kit import I18nView

from ..domain import carousel_slides as rules
from ..domain import indicator_measures as measures
from .indicator_view import (
    PROCESS_SLOTS,
    daily_charts,
    day_title,
    dials_of,
    monthly_charts,
    process_limit,
    setup_charts,
    tv_timing,
    whole,
)
from .oee_format import num, pct

CAROUSELS_PATH = "/indicators/carousels"
ADMIN_PATH = "/admin/carousels"
LOSS_SERIES = (("stop", "Programmed stops", 3), ("setup", "Setup", 2), ("tech", "Technical deviations", 7),
               ("org", "Organizational deviations", 4))
CHART_KINDS = ("panel", "production", "oee_days", "monthly")
FILTER_LABELS = (("pdcl", "Product line"), ("process", "Process"), ("mae", "Machine (MAE)"))


def carousel_path(carousel_id):
    return f"/indicators/carousel/{carousel_id}"


def percent(value):
    return I18nView.fmt_num(value, 0) + "%"


def oee_day_charts(data, height):
    t = I18nView.t
    days = data["chart_days"]
    facts = data["chart_facts"]
    metas = data.get("metas") or {}
    processes = measures.process_names(facts)
    size = max(170, int(height / max(len(processes), 1)))
    out = []
    for i, process in enumerate(processes):
        group = [f for f in facts if measures.process_of(f) == process]
        slot = PROCESS_SLOTS[i % len(PROCESS_SLOTS)]
        values = [(v or 0.0) * 100 for v in measures.oee_by_day(group, days)]
        goal = measures.machine_oee(group, metas)[1]["meta"]
        line = (t("OEE goal"), [goal * 100] * len(days)) if goal else None
        svg = charts.combo_svg([str(int(d[8:])) for d in days], [(t("OEE"), values, slot)], line, height=size,
                               fmt=percent, line_shared=True, titles=[day_title(d) for d in days], y_title=t("OEE"))
        out.append({"name": process, "slot": slot, "svg": svg, "goal": goal})
    return out


def losses_chart(data, height):
    t = I18nView.t
    rows = measures.losses_by_machine(data["facts"])
    labels = [mae for mae, _found in rows]
    bars = [(t(name), [found[key] for _mae, found in rows], slot) for key, name, slot in LOSS_SERIES]
    return charts.combo_svg(labels, bars, height=height, fmt=whole, titles=labels, y_title=t("Minutes"),
                            cat_f=[[("mae", mae)] for mae in labels])


def has_data(kind, data):
    return bool(data["chart_facts"] if kind in CHART_KINDS else data["facts"])


def slide_context(item, values=DEFAULTS, views=()):
    slide, data = item["slide"], item["data"]
    kind = slide["kind"]
    limit = process_limit(values)
    big, small = int(values["tv.carousel_chart_height"]), int(values["tv.chart_height"])
    ctx = {key: data[key] for key in ("view", "month", "t", "goal_until", "goal_total", "sel_pdcl", "sel_process",
                                      "sel_mae")}
    ctx.update(views=views, pct=pct, num=num, tv=True, slide_kind=kind, has_data=has_data(kind, data), oee_dials=[])
    if kind in ("panel", "oee"):
        ctx["oee_dials"] = dials_of(data, limit)
    if kind in ("panel", "pieces"):
        ctx.update(daily_charts(data, small, limit))
    elif kind == "production":
        ctx.update(daily_charts(data, big, limit))
    elif kind == "oee_days":
        ctx["oee_days"] = oee_day_charts(data, big)
    elif kind == "losses":
        ctx.update(losses=losses_chart(data, big),
                   loss_legend=[(I18nView.t(name), slot) for _key, name, slot in LOSS_SERIES])
    elif kind == "hours":
        slots, maes, cells, slot_totals, mae_totals, grand = measures.hour_matrix(data["facts"])
        ctx.update(slots=slots, maes=maes, cells=cells, slot_totals=slot_totals, mae_totals=mae_totals, grand=grand)
    elif kind == "part_numbers":
        ctx["pn"] = measures.by_pn(data["facts"])
    elif kind == "monthly":
        ctx.update(monthly_charts(data, big))
    elif kind == "setup":
        ctx.update(setup_charts(data, big), day_from=data["day_from"], day_to=data["day_to"])
    return ctx


def slide_chips(slide, data):
    t = I18nView.t
    kind = slide["kind"]
    chips = []
    if rules.uses_area(kind):
        chips.append(t(rules.AREA_NAMES.get(slide["area"], "Machining")))
    if kind == "setup" and rules.uses_period(kind) and slide["period"] != "month":
        chips.append(f"{I18nView.fmt_date(date.fromisoformat(data['day_from']))} – "
                     f"{I18nView.fmt_date(date.fromisoformat(data['day_to']))}")
    elif rules.uses_period(kind) and slide["period"] != "month":
        chips.append(t(rules.PERIOD_NAMES[slide["period"]]))
    elif kind == "monthly":
        chips.append(data["month"][:4])
    else:
        chips.append(I18nView.month_year(date.fromisoformat(data["month"] + "-01")))
    filters = [(t(label), ", ".join(rules.values_of(slide[field]))) for field, label in FILTER_LABELS if slide[field]]
    return chips, filters


def slide_entry(item, values=DEFAULTS, views=()):
    slide = item["slide"]
    chips, filters = slide_chips(slide, item["data"])
    return {"id": slide["id"], "seconds": item["seconds"], "kind": slide["kind"],
            "title": slide["title"] or I18nView.t(rules.KIND_NAMES[slide["kind"]]), "chips": chips,
            "filters": filters, "ctx": slide_context(item, values, views)}


def board_context(board, live, values=DEFAULTS, views=()):
    now = live["now"]
    return {"carousel": board["carousel"], "slides": [slide_entry(item, values, views) for item in board["slides"]],
            "hidden": board["hidden"], "shape": board["shape"], "stamp": live["stamp"], "stamp_url": live["stamp_url"],
            "zone": live["zone"], "updated": now.strftime("%H:%M:%S"), "clock": now.strftime("%H:%M"),
            "day_label": day_title(now.date().isoformat()), "timing": tv_timing(values), "list_path": CAROUSELS_PATH,
            "admin_path": ADMIN_PATH, "tv": True}


def list_context(rows, views, admin):
    return {"carousels": [dict(r, path=carousel_path(r["id"])) for r in rows], "views": views, "view": "carousels",
            "admin": admin, "admin_path": ADMIN_PATH}


def admin_list_context(page, tabs):
    return dict(page, tabs=tabs, tab="carousels", kinds=rules.KINDS, path=ADMIN_PATH)


def admin_edit_context(page, tabs):
    return dict(page, tabs=tabs, tab="carousels", kinds=rules.KINDS, kind_names=rules.KIND_NAMES, areas=rules.AREAS,
                periods=rules.PERIODS, area_kinds=[k for k, _n, _t in rules.KINDS if rules.uses_area(k)],
                period_kinds=list(rules.PERIOD_KINDS), path=ADMIN_PATH, open_path=carousel_path(page["carousel"]["id"]),
                filter_labels=FILTER_LABELS, area_names=rules.AREA_NAMES, period_names=rules.PERIOD_NAMES)

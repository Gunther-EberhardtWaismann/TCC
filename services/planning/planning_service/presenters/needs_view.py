from types import MappingProxyType

from relowisa_shared.i18n import MONTHS, MONTHS_ABBR
from relowisa_shared.parameters.kinds import number_text
from relowisa_shared.web import charts
from relowisa_shared.web.template_kit import I18nView

COLUMN_TIPS = MappingProxyType({
    "Backlog": "Deliveries dated before today (late).",
    "CW": "Deliveries of the current week, from today on. Weeks run Monday to Sunday.",
    "CW+1": "Deliveries of the next week.", "CW+2": "Deliveries of the week after next."})
STATUS_NOTES = MappingProxyType({
    "below": "Below the minimum: replenish.", "within": "Between the minimum and the maximum.",
    "above": "Above the maximum.",
    "exotic": "No minimum and maximum: no kanban cards in the month and less than {share} % of the demand of the page "
              "(backlog + {months} months from the current one)."})
ESTIMATE_NOTE = ("No kanban cards in the month: the average of a month ÷ {days} working days × {low} days is the minimum "
                 "and × {high} days the maximum, rounded up to an even number.")
ESTIMATE_TIP = ("Materials without kanban cards in the month whose minimum and maximum come from their demand (backlog + "
                "{months} months from the current one); less than {share} % of the demand of the page stays Exotic.")
WINDOW_LABEL = "Backlog + {months} months from the current one"
RAW_TIP = "Raw material stock in {raw} (blocked stock Q, S and R does not count)."
LIMIT_TIPS = MappingProxyType({
    "min": "Minimum of the kanban calculation (market minimum) of the loop, in the month of its last parameter "
           "configuration.",
    "max": "Maximum of the kanban calculation (market maximum) of the loop, in the month of its last parameter "
           "configuration."})
LIMIT_RULE = ("Kanban calculation of each loop in the month of its last parameter configuration (Parameters); the year "
              "and month filters do not change it.")
MONTH_NUMBERS = tuple(range(1, 13))
CHART_WIDTH = 640
CHART_HEIGHT = 300


def rule_values(settings):
    rule = settings.estimate
    return {"share": number_text(rule.share), "months": rule.months, "days": rule.days, "low": rule.min_days,
            "high": rule.max_days, "raw": settings.raw_location}


def notes(settings):
    values = rule_values(settings)
    return {"status_notes": {key: text.format(**values) for key, text in STATUS_NOTES.items()},
            "estimate_note": ESTIMATE_NOTE.format(**values),
            "estimate_tip": I18nView.t(ESTIMATE_TIP, **values),
            "window_label": WINDOW_LABEL.format(**values), "rules": values}


def num(value, decimals=0):
    return "—" if value is None else I18nView.fmt_num(value, decimals)


def whole(value):
    return I18nView.fmt_num(value, 0)


def column_tip(header, kind, arg, raw=""):
    t = I18nView.t
    if kind == "demand":
        return t(COLUMN_TIPS.get(header, "Demand of the period."))
    if kind == "loc":
        return f"{t('Total stock in the storage location')} {header}"
    if kind == "visual":
        return t("Stock of the control point (blue column) against its minimum and maximum: Below, Within or Above; "
                 "Exotic when there is no minimum and maximum.")
    if kind in LIMIT_TIPS:
        return t(LIMIT_TIPS[kind]) + " " + t("Without cards in the month: estimated from the demand (≈).")
    if kind == "pos":
        chain, position = arg
        return f"{t('Stock in the position')} {position} " + (f"{t('of')} OSU{chain}" if chain else t("of the material"))
    if kind == "mp":
        return t(RAW_TIP.format(raw=raw))
    return ""


def limit_tip(limits):
    if not limits:
        return ""
    return I18nView.t(LIMIT_RULE) + " " + "; ".join(f"{name}: {', '.join(str(n) for n in loops)}"
                                                     for name, loops in limits)


def named_months(groups):
    names = MONTHS[I18nView.current()]
    return [(names[int(month) - 1], loops) for month, loops in groups]


def month_labels():
    return [MONTHS_ABBR[I18nView.current()][m] for m in range(12)]


def month_titles():
    return [MONTHS[I18nView.current()][m - 1] for m in MONTH_NUMBERS]


def year_chart(data, labels):
    by_year_month = data["by_year_month"]
    years = sorted({year for year, _month in by_year_month})
    if not years:
        return "", []
    series = [(str(year), [by_year_month.get((year, month), 0.0) for month in MONTH_NUMBERS]) for year in years]
    chart = charts.bars_svg(labels, series, fmt=whole, width=CHART_WIDTH, height=CHART_HEIGHT,
                            series_f=("year", [str(y) for y in years]), cat_f=("month", list(MONTH_NUMBERS)),
                            titles=month_titles(), y_title=I18nView.t("Pieces"))
    return chart, [str(y) for y in years]


def element_chart(data, labels):
    by_element = data["by_element"]
    elements = sorted({element for element, _month in by_element})
    if not elements:
        return "", []
    series = [(element, [by_element.get((element, month), 0.0) for month in MONTH_NUMBERS]) for element in elements]
    chart = charts.bars_svg(labels, series, stacked=True, fmt=whole, width=CHART_WIDTH, height=CHART_HEIGHT,
                            series_f=("element", elements), cat_f=("month", list(MONTH_NUMBERS)),
                            titles=month_titles(), y_title=I18nView.t("Pieces"))
    return chart, elements


def demand_pie(data):
    parts = sorted(((row["key"], sum(row["months"].values())) for row in data["rows"]), key=lambda kv: -kv[1])
    if not any(value for _key, value in parts):
        return ""
    return charts.donut_block([(key, key, value) for key, value in parts], fmt=whole, field="q",
                              total_label="Annual demand", item_label="materials",
                              table_head=(I18nView.t("Material"), I18nView.t("Demand")))


def side_rows(data, most):
    return [(row["key"], row["tn"], [sum(v for (_y, m), v in row["months"].items() if m == month)
                                     for month in MONTH_NUMBERS])
            for row in data["rows"] if any(row["months"].values())][:most]


def paint_pie(data):
    return charts.donut_block([(name, name, sum(values)) for name, values in data["by_planner"]], fmt=whole,
                              field="planner", total_label="Material in painting", item_label="planners",
                              details={name: list(zip(data["steps"], values)) for name, values in data["by_planner"]},
                              table_head=(I18nView.t("Planner"), I18nView.t("Pieces")), value_label="Pieces")


def chart_values(page, variants, settings):
    labels = month_labels()
    empty = {"chart_year": "", "chart_elem": "", "pie": "", "legend_year": [], "legend_elem": [], "side": [],
             "month_labels": labels}
    data = variants.get("data")
    if not data:
        return empty
    if page == "paint":
        return dict(empty, pie=paint_pie(data))
    chart_year, legend_year = year_chart(variants["year"], labels)
    chart_elem, legend_elem = element_chart(variants["element"], labels)
    return dict(empty, chart_year=chart_year, legend_year=legend_year, chart_elem=chart_elem, legend_elem=legend_elem,
                pie=demand_pie(variants["pie"]), side=side_rows(data, settings.side_rows))

from html import escape

from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.parameters.kinds import number_text
from relowisa_shared.web.template_kit import I18nView

from ..domain import oee_sheet


def pct(value, decimals=1):
    return "—" if value is None else I18nView.fmt_num(value * 100, decimals) + "%"


def num(value, decimals=0):
    return "—" if value is None else I18nView.fmt_num(value, decimals)


def perf(value):
    if value is None:
        return "—"
    return ("−" if value > 0 else "+") + I18nView.fmt_num(abs(value) * 100, 1) + "%"


def limits_of(values=DEFAULTS):
    return float(values["oee.good"]) / 100, float(values["oee.fair"]) / 100


def tone(value, limits=None):
    if value is None:
        return "neutral"
    good, fair = limits_of() if limits is None else limits
    return "positive" if value >= good else ("critical" if value >= fair else "negative")


def toner(values=DEFAULTS):
    limits = limits_of(values)
    return lambda value: tone(value, limits)


def colour_values(values=DEFAULTS):
    return {"good": number_text(values["oee.good"]), "fair": number_text(values["oee.fair"])}


def sheet_settings(values=DEFAULTS):
    good, fair = limits_of(values)
    return {"good": good, "fair": fair, "retry": int(values["oee.retry_seconds"]) * 1000}


def reason_select(reasons):
    labels = dict(oee_sheet.CATEGORIES)

    def render(name, category, value):
        options = list(reasons.get(category, []))
        if value and value not in options:
            options.append(value)
        if category == "tool" and not options:
            return (f'<input type="text" name="{escape(name)}" value="{escape(value or "")}" '
                    f'placeholder="Tool" aria-label="Broken tool">')
        label = labels[category]
        html = [f'<select name="{escape(name)}" aria-label="{escape(label)}">'
                f'<option value="">— {escape(label.lower())} —</option>']
        for option in options:
            selected = " selected" if option == value else ""
            html.append(f'<option value="{escape(option)}"{selected}>{escape(option)}</option>')
        html.append("</select>")
        return "".join(html)
    return render


def goal_value(pieces):
    return "" if pieces is None else ("%.6f" % pieces).rstrip("0").rstrip(".")


def disc_labels(part_numbers):
    labels = {p["material"]: p.get("disc_label") or "" for p in part_numbers}
    return lambda material: labels.get(str(material or "").strip(), "")

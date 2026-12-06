from relowisa_shared.parameters import DEFAULTS

SETTING_KEYS = ("demand_year", "demand_synced_at", "demand_summary")


def family_words(values=DEFAULTS):
    return tuple(values["families.demand_words"])


def guess_family(description, words=None):
    text = (description or "").upper()
    for word, family in (family_words() if words is None else words):
        if word in text:
            return family
    return ""


def monthly_demand(rows):
    demand, months_with_data = {}, set()
    for material, month, qty in rows:
        if material and str(month or "").isdigit():
            demand.setdefault(material, {})[int(month)] = float(qty or 0)
            months_with_data.add(int(month))
    return demand, months_with_data


def demand_row(months, months_with_data):
    return [(months.get(m, 0.0) if m in months_with_data else None) for m in range(1, 13)]


def clean_text(text):
    return " ".join(str(text or "").split())


def summary_text(with_demand, created):
    return f"{with_demand} materials with demand; {created} new"

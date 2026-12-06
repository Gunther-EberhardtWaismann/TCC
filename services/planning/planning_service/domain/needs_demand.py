from collections import defaultdict
from datetime import date

from .needs_settings import DEFAULT


def excluded_text(text, texts=DEFAULT.excluded_texts):
    up = " ".join((text or "").upper().split())
    return any(word in up for word in texts)


def visible_elements(elements, excluded=DEFAULT.excluded_elements):
    return [e for e in elements if e not in excluded]


def weeknum(day):
    first = date(day.year, 1, 1)
    return (day.timetuple().tm_yday - 1 + first.weekday()) // 7 + 1


def parsed_day(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def wanted_element(element, wanted, excluded=DEFAULT.excluded_elements):
    if element is None:
        return False
    return element in wanted if wanted else element not in excluded


def grouped(rows, elements, customers, excluded=DEFAULT.excluded_elements):
    wanted_elements, wanted_customers = set(elements or ()), set(customers or ())
    groups = {}
    for material, element, customer, day, quantity, controller, text in rows:
        if not wanted_element(element, wanted_elements, excluded):
            continue
        if wanted_customers and customer not in wanted_customers:
            continue
        found = groups.get((material, element, day))
        if found is None:
            groups[(material, element, day)] = [quantity, controller, text]
        else:
            found[0] += quantity
            found[1], found[2] = max(found[1], controller), max(found[2], text)
    return groups


def new_bucket(controller, text):
    return {"backlog": 0.0, "cw": 0.0, "cw1": 0.0, "cw2": 0.0, "ctl": controller, "txt": text,
            "months": defaultdict(float), "elements": defaultdict(float)}


def in_period(day, year, month):
    return not (year and str(day.year) != year) and not (month and day.month != int(month))


def week_bucket(day, today):
    if day.year != today.year:
        return None
    week, this_week = weeknum(day), weeknum(today)
    if week == this_week and day >= today:
        return "cw"
    if week == this_week + 1:
        return "cw1"
    return "cw2" if week == this_week + 2 else None


def demand_by_material(rows, filters, today, settings=DEFAULT):
    per = {}
    found = grouped(rows, filters.elements, filters.customers, settings.excluded_elements)
    for (material, element, day_text), (quantity, controller, text) in found.items():
        day = parsed_day(day_text)
        if day is None or not in_period(day, filters.year, filters.month):
            continue
        bucket = per.get(material)
        if bucket is None:
            bucket = per[material] = new_bucket(controller, text)
        bucket["ctl"], bucket["txt"] = max(bucket["ctl"], controller), max(bucket["txt"], text)
        if day < today:
            bucket["backlog"] += quantity
        week = week_bucket(day, today)
        if week:
            bucket[week] += quantity
        bucket["months"][(day.year, day.month)] += quantity
        bucket["elements"][(element, day.month)] += quantity
    return per


def month_after(year, month, n):
    shifted = month - 1 + n
    return year + shifted // 12, shifted % 12 + 1


def forecast_totals(rows, today, settings=DEFAULT):
    months = {month_after(today.year, today.month, n) for n in range(settings.estimate.months)}
    totals = defaultdict(float)
    for material, element, _customer, day_text, quantity, _controller, _text in rows:
        if element is None or element in settings.excluded_elements:
            continue
        day = parsed_day(day_text)
        if day is not None and (day < today or (day.year, day.month) in months):
            totals[material] += quantity
    return dict(totals)

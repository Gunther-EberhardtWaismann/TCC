import hashlib
from datetime import timedelta
from types import MappingProxyType

from .errors import ProductionError

KINDS = (
    ("panel", "Full panel", "OEE by machine, good pieces and the production of the month, as on the TV panel."),
    ("production", "Production by day",
     "Good pieces of each day of the month by shift (or by process), with the goal line."),
    ("oee", "OEE by machine", "One dial per machine and one total dial per process."),
    ("pieces", "Good pieces against the goal", "Good pieces against the goal until yesterday, one dial per process."),
    ("oee_days", "OEE by day", "OEE of each day of the month against the OEE goal, one chart per process."),
    ("losses", "Losses by machine",
     "Minutes of programmed stops, setup, technical and organizational deviations of each machine."),
    ("hours", "Time slot by machine", "Good pieces, OEE and losses of each time slot and machine."),
    ("part_numbers", "Part numbers", "Good and non-conforming pieces of each part number."),
    ("monthly", "Production by month", "Good and non-conforming pieces of each month of the year (machining)."),
    ("setup", "Setup per day", "Setup minutes, number of setups and average setup time (assembly)."),
)
KIND_NAMES = MappingProxyType({key: name for key, name, _text in KINDS})
AREAS = (("production", "Machining"), ("assembly", "Assembly and test"))
AREA_NAMES = MappingProxyType(dict(AREAS))
PERIODS = (("month", "Current month"), ("week", "Last 7 days"), ("yesterday", "Yesterday"), ("today", "Today"))
PERIOD_NAMES = MappingProxyType(dict(PERIODS))
FIXED_VIEWS = MappingProxyType({"monthly": "monthly", "setup": "setup"})
PERIOD_KINDS = ("panel", "oee", "pieces", "losses", "hours", "part_numbers", "setup")
FILTER_FIELDS = ("pdcl", "process", "mae")
SLIDE_KEYS = ("id", "seq", "kind", "title", "area", "period", "pdcl", "process", "mae", "seconds")
CAROUSEL_KEYS = ("id", "name", "slide_seconds", "active")
NAME_LENGTH = 80
TITLE_LENGTH = 120
VALUE_LENGTH = 60
MOST_VALUES = 50
MOST_SLIDES = 40
SHORTEST = 5
LONGEST = 600


def spaced(text):
    return " ".join(str(text or "").split())


def clean_seconds(text):
    text = str(text or "").strip().replace(",", ".")
    if not text:
        return 0
    try:
        value = int(float(text))
    except ValueError as exc:
        raise ProductionError("The time of a slide must be a whole number of seconds.") from exc
    if value and not SHORTEST <= value <= LONGEST:
        raise ProductionError("The time of a slide goes from 5 to 600 seconds (empty: the standard time).")
    return value


def carousel_values(name, seconds, active):
    name = spaced(name)
    if not name:
        raise ProductionError("Give the carousel a name.")
    if len(name) > NAME_LENGTH:
        raise ProductionError("The name of the carousel holds at most 80 characters.")
    return {"name": name, "slide_seconds": clean_seconds(seconds), "active": 1 if active else 0}


def clean_values(values):
    found = []
    for value in values:
        value = spaced(value)[:VALUE_LENGTH]
        if value and value not in found:
            found.append(value)
    return found[:MOST_VALUES]


def slide_values(kind, title, area, period, seconds, filters):
    if kind not in KIND_NAMES:
        raise ProductionError("Choose the indicator of the slide.")
    title = spaced(title)
    if len(title) > TITLE_LENGTH:
        raise ProductionError("The title of the slide holds at most 120 characters.")
    values = {"kind": kind, "title": title, "area": area if area in AREA_NAMES else "production",
              "period": period if period in PERIOD_NAMES else "month", "seconds": clean_seconds(seconds)}
    for field in FILTER_FIELDS:
        values[field] = "\n".join(clean_values(filters.get(field, ())))
    return values


def values_of(text):
    return tuple(v.strip() for v in str(text or "").split("\n") if v.strip())


def view_of(slide):
    return FIXED_VIEWS.get(slide["kind"], slide["area"] if slide["area"] in AREA_NAMES else "production")


def uses_area(kind):
    return kind not in FIXED_VIEWS


def uses_period(kind):
    return kind in PERIOD_KINDS


def period_window(period, today):
    if period == "today":
        return today, today
    if period == "yesterday":
        day = today - timedelta(days=1)
        return day, day
    if period == "week":
        return max(today - timedelta(days=6), today.replace(day=1)), today
    return None


def query_values(slide, today):
    view = view_of(slide)
    window = period_window(slide["period"], today) if uses_period(slide["kind"]) else None
    month = (window[1] if window else today).strftime("%Y-%m")
    values = {"view": view, "months": (month,), "month": month, "day_from": "", "day_to": "", "days": frozenset()}
    values.update({field: values_of(slide[field]) for field in FILTER_FIELDS})
    if window and view == "setup":
        values.update(day_from=window[0].isoformat(), day_to=window[1].isoformat())
    elif window:
        values["days"] = frozenset(range(window[0].day, window[1].day + 1))
    return values


def seconds_of(slide, carousel, standard):
    return int(slide["seconds"] or carousel["slide_seconds"] or standard)


def shape_of(carousel, slides):
    data = (tuple(carousel.get(k) for k in CAROUSEL_KEYS), tuple(tuple(s.get(k) for k in SLIDE_KEYS) for s in slides))
    return hashlib.sha256(repr(data).encode("utf-8")).hexdigest()[:16]


def moved(ids, slide_id, step):
    order = list(ids)
    if slide_id not in order:
        return order
    i = order.index(slide_id)
    j = min(max(i + step, 0), len(order) - 1)
    order.insert(j, order.pop(i))
    return order

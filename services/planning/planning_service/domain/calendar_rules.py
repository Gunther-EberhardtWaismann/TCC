import calendar
from datetime import datetime, timedelta
from types import MappingProxyType

from relowisa_shared.platform import WEEKDAY_NAMES

DEFAULT_HOLIDAYS = (
    ("01-01", "New Year's Day"), ("03-04", "Carnival"), ("04-18", "Good Friday"),
    ("04-21", "Tiradentes Day"), ("05-01", "Labour Day"), ("06-19", "Corpus Christi"),
    ("09-07", "Independence Day"), ("10-12", "Our Lady of Aparecida"), ("11-02", "All Souls' Day"),
    ("11-15", "Republic Proclamation Day"), ("12-25", "Christmas Day"),
)
EMPTY_POT = MappingProxyType({"pot_total": 0, "pot_days": 0, "pot_average": 0, "total_days": 0})


def month_bounds(year, month):
    last = calendar.monthrange(year, month)[1]
    return datetime(year, month, 1), datetime(year, month, last)


def parse_evaluation_month(evaluation_month, default_year):
    text = str(evaluation_month)
    if "/" in text:
        month_text, year_text = text.split("/")
        return int(year_text), int(month_text)
    return default_year, int(text)


def month_field(evaluation_month):
    text = str(evaluation_month or "")
    return f"demand_{text.split('/')[0] if '/' in text else text.zfill(2)}"


def month_days(year, month):
    first, last = month_bounds(year, month)
    return [first + timedelta(days=offset) for offset in range((last - first).days + 1)]


def calendar_rows(year, month, holiday_dates, nominal):
    rows = []
    for day in month_days(year, month):
        text = day.strftime("%Y-%m-%d")
        produce = day.weekday() < 5 and text not in holiday_dates
        rows.append((text, WEEKDAY_NAMES[day.weekday()], produce, nominal if produce else 0))
    return rows


def monthly_pot(days):
    if not days:
        return dict(EMPTY_POT)
    production = [d for d in days if d["produce"]]
    total = sum(d["pot_minutes"] for d in production)
    return {"pot_total": total, "pot_days": len(production),
            "pot_average": total / len(production) if production else 0, "total_days": len(days)}


def business_days(year, month, holiday_dates, holiday_count):
    days = month_days(year, month)
    return {
        "total_days": len(days),
        "business_days": sum(1 for d in days if d.weekday() < 5 and d.strftime("%Y-%m-%d") not in holiday_dates),
        "saturdays": sum(1 for d in days if d.weekday() == 5),
        "sundays": sum(1 for d in days if d.weekday() == 6),
        "holidays": holiday_count,
    }


def weekday_name(day):
    return WEEKDAY_NAMES[day.weekday()]

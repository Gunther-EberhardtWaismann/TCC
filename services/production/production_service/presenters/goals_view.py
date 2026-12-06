from datetime import date, timedelta

from relowisa_shared.web.template_kit import I18nView

from ..domain import goal_names
from .oee_format import goal_value, num


def translated_import(last_import):
    if not last_import:
        return last_import
    parts = (last_import["message"] or "").split("; ")
    return dict(last_import, message="; ".join(I18nView.translate(part) for part in parts if part))


def page_context(data, today, can_change, last_import, error):
    year, month, values = data["year"], data["month"], data["values"]
    days = [{"n": d.day, "wd": d.isoweekday(), "weekday": I18nView.weekday_abbr(d), "weekend": d.isoweekday() >= 6,
             "today": d == today, "value": goal_value(values.get(d.day))} for d in goal_names.month_days(year, month)]
    total = sum(values.values())
    first = date(year, month, 1)
    return {"groups": data["groups"], "process": data["process"], "year": year, "month": month, "years": data["years"],
            "days": days, "lead": first.weekday(),
            "weekdays": [I18nView.weekday_abbr(first + timedelta(days=n - first.weekday())) for n in range(7)],
            "total": num(total, 0 if total == int(total) else 1), "count": len(values), "editable": data["editable"],
            "can_import": can_change, "last_import": translated_import(last_import), "error": error,
            "month_title": I18nView.month_year(first)}

import json
from urllib.parse import quote

from ..i18n import formats


def fmt_due(days):
    if days is None:
        return "—"
    if days < 0:
        return f"{-days} d overdue"
    if days == 0:
        return "Today"
    if days == 1:
        return "Tomorrow"
    return f"in {days} d"


def fmt_number(value, decimals=0, language="en-GB"):
    if value is None or value == "":
        return "—"
    try:
        return formats.number(language, value, decimals)
    except (TypeError, ValueError):
        return str(value)


def url_quote(value):
    return quote(str(value), safe="")


def query_string(**params):
    parts = []
    for key, value in params.items():
        values = value if isinstance(value, (list, tuple)) else [value]
        for item in values:
            if item not in (None, ""):
                parts.append(f"{key}={url_quote(item)}")
    return ("?" + "&".join(parts)) if parts else ""


def json_dumps(value):
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def icon(name, css=""):
    return (f'<svg class="icon {css}" aria-hidden="true" focusable="false">'
            f'<use href="#i-{name}"></use></svg>')

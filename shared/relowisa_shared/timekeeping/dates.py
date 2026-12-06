import re
from datetime import date, datetime
from types import MappingProxyType

FORMATS = MappingProxyType({
    "dd.mm.yyyy": ("%d.%m.%Y", "dmy", "."),
    "dd/mm/yyyy": ("%d/%m/%Y", "dmy", "/"),
    "yyyy-mm-dd": ("%Y-%m-%d", "ymd", "-"),
    "mm/dd/yyyy": ("%m/%d/%Y", "mdy", "/"),
})
DEFAULT = "dd.mm.yyyy"
LETTERS = MappingProxyType({"pt": ("DD", "MM", "AAAA"), "es": ("DD", "MM", "AAAA"), "en": ("DD", "MM", "YYYY"),
                            "de": ("TT", "MM", "JJJJ")})
ISO = re.compile(r"(?<![\w/-])(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?(\.\d+)?)?(?![\w/-])")


def valid_key(key):
    return key if key in FORMATS else DEFAULT


def date_of(value):
    if isinstance(value, datetime):
        return value.date(), value.strftime("%H:%M:%S")
    if isinstance(value, date):
        return value, ""
    text = str(value or "").strip()
    try:
        day = datetime.strptime(text[:10], "%Y-%m-%d").date()
    except ValueError:
        return None, ""
    return day, text[11:].strip() if len(text) > 10 and text[10] in " T" else ""


def date_text(value, key=DEFAULT):
    if value in (None, ""):
        return "—"
    day, _time = date_of(value)
    return day.strftime(FORMATS[valid_key(key)][0]) if day else str(value)


def datetime_text(value, key=DEFAULT, seconds=False):
    day, time_text = date_of(value)
    if not day:
        return date_text(value, key)
    time_text = time_text[:8] if seconds else time_text[:5]
    return (date_text(day, key) + " " + time_text).strip()


def day_month(value, key=DEFAULT):
    day, _time = date_of(value)
    if not day:
        return str(value or "")
    _fmt, order, sep = FORMATS[valid_key(key)]
    parts = {"d": f"{day.day:02d}", "m": f"{day.month:02d}"}
    return sep.join(parts[c] for c in order if c in parts)


def month_text(value, key=DEFAULT):
    m = re.fullmatch(r"(\d{4})-(\d{2})", str(value or "").strip()[:7])
    if not m or not 1 <= int(m.group(2)) <= 12:
        return str(value or "")
    _fmt, order, sep = FORMATS[valid_key(key)]
    parts = {"y": m.group(1), "m": m.group(2)}
    return sep.join(parts[c] for c in order if c in parts)


def placeholder(lang="en", month=False, key=DEFAULT):
    d, m, y = LETTERS.get(str(lang)[:2].lower(), LETTERS["en"])
    _fmt, order, sep = FORMATS[valid_key(key)]
    parts = {"d": d, "m": m, "y": y}
    return sep.join(parts[c] for c in order if not (month and c == "d"))


def in_text(text, key=DEFAULT):
    if not text or "-" not in text:
        return text
    pattern = FORMATS[valid_key(key)][0]

    def one(m):
        try:
            day = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return m.group(0)
        out = day.strftime(pattern)
        if m.group(4):
            out += f" {m.group(4)}:{m.group(5)}" + (f":{m.group(6)}" if m.group(6) else "") + (m.group(7) or "")
        return out
    return ISO.sub(one, text)

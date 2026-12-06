from .languages import DECIMAL, MONTHS, WEEKDAYS, WEEKDAYS_ABBR


def month_names(code):
    return list(MONTHS[code])


def month_name(code, month):
    return MONTHS[code][month - 1]


def month_year(code, day):
    return f"{month_name(code, day.month)} {day.year}"


def weekday(code, day):
    return WEEKDAYS[code][day.weekday()]


def weekday_abbr(code, day):
    return WEEKDAYS_ABBR[code][day.weekday()]


def number(code, value, decimals=0):
    text = f"{float(value):,.{decimals}f}"
    dec, thou = DECIMAL[code]
    if (dec, thou) == (".", ","):
        return text
    return text.replace(",", "\0").replace(".", dec).replace("\0", thou)

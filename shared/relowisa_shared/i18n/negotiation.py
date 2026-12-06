from .languages import CODES, DEFAULT, PRIMARY


def choose_language(cookie_value, accept_language):
    if cookie_value in CODES:
        return cookie_value
    for part in (accept_language or "").split(","):
        tag = part.split(";")[0].strip()
        if tag in CODES:
            return tag
        if tag[:2].lower() in PRIMARY:
            return PRIMARY[tag[:2].lower()]
    return DEFAULT

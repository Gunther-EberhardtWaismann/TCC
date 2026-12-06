import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
MASK = "[e-mail]"


def scrub(text):
    if not text or "@" not in text:
        return text
    return EMAIL.sub(MASK, text)

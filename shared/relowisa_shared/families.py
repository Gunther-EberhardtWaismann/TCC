import re
import unicodedata

CODE = re.compile(r"[A-Z0-9_]{1,30}")
RETIRED = frozenset({"OTHER", "OUTROS"})
KEYWORDS = (("CILINDR", "CYLINDERS"), ("CYLINDER", "CYLINDERS"), ("CARCA", "HOUSINGS"), ("HOUSING", "HOUSINGS"),
            ("DISCO", "DISCS"), ("DISC", "DISCS"), ("PLACA", "PLATES"), ("PLATE", "PLATES"),
            ("EIXO", "SHAFTS"), ("SHAFT", "SHAFTS"))


def normalize(value):
    text = str(value or "").strip().upper()
    return text if CODE.fullmatch(text) and text not in RETIRED else None


def guess_from_text(text):
    upper = str(text or "").upper()
    for key, family in KEYWORDS:
        if key in upper:
            return family
    return None


def plain(text):
    return unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii").strip()


def code_for(name, taken):
    base = re.sub(r"[^A-Z0-9]+", "_", plain(name).upper()).strip("_")[:26] or "FAMILY"
    if base in RETIRED:
        base = base + "_1"
    code, n = base, 2
    while code in taken:
        code, n = "%s_%d" % (base, n), n + 1
    return code


def resolve(text, registry):
    wanted = plain(text).casefold()
    if not wanted:
        return None
    for code, row in registry.items():
        if wanted in (code.casefold(), plain(row.get("name")).casefold()):
            return code
    return None

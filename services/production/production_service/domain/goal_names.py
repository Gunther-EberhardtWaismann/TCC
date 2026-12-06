import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta

YEARS = range(2000, 2101)
SMALL_WORDS = frozenset({"a", "o", "e", "de", "da", "do", "das", "dos", "em", "en", "y", "del", "la", "el", "of", "the",
                         "and", "und", "der", "die"})
CODE = re.compile(r"^[a-z]+\d[a-z0-9]*$")


def key(name):
    text = unicodedata.normalize("NFKD", str(name or ""))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split()).casefold()


def words(name):
    return frozenset(w if CODE.match(w) else w[:5] for w in re.findall(r"[a-z0-9]+", key(name)) if w not in SMALL_WORDS)


def by_words(name, areas):
    mine = words(name)
    if not mine:
        return None
    sets = {area: words(area) for area in areas}
    count = Counter(w for found in sets.values() for w in found)
    same = [area for area, found in sets.items() if found == mine]
    if len(same) == 1:
        return same[0]

    def foreign(extra, area):
        return any(count[w] == 1 and w not in sets[area] for w in extra)

    inside = [area for area, found in sets.items()
              if found and ((found <= mine and not foreign(mine - found, area)) or mine <= found)]
    if len(inside) == 1:
        return inside[0]
    owners = {area for w in mine if count[w] == 1 for area, found in sets.items() if w in found}
    if len(owners) == 1:
        area = owners.pop()
        if all(w in sets[area] or CODE.match(w) for w in mine):
            return area
    return None


def canonical(name, known):
    clean = str(name or "").strip()
    return known.get(key(clean), clean)


def month_days(year, month):
    first = date(year, month, 1)
    after = date(year + (month == 12), month % 12 + 1, 1)
    return [first + timedelta(days=n) for n in range((after - first).days)]


def number(text):
    try:
        value = float(str(text).strip().replace(",", "."))
    except ValueError:
        return None
    return value if value == value and value not in (float("inf"), float("-inf")) else None


def known_names(area_names, other_names):
    known = {}
    for name in area_names:
        if name and str(name).strip():
            known.setdefault(key(name), str(name).strip())
    for name in other_names:
        known.setdefault(key(name), name)
    return known


def month_values(rows, process):
    wanted, exact, other = key(process), {}, {}
    for name, day, pieces in rows:
        if key(name) == wanted:
            (exact if name == process else other)[int(str(day)[8:10])] = float(pieces or 0)
    other.update(exact)
    return other


def year_choices(stored_years, chosen, this_year):
    found = {this_year - 1, this_year, this_year + 1, chosen}
    for year in stored_years:
        if str(year or "").isdigit() and int(year) in YEARS:
            found.add(int(year))
    return sorted(y for y in found if y in YEARS)


def spellings(stored_names, process):
    wanted = key(process)
    return sorted({name for name in stored_names if key(name) == wanted} | {process})


def chosen_days(year, month, values):
    days = {d.day: d.isoformat() for d in month_days(year, month)}
    return {days[n]: pieces for n, pieces in values.items() if n in days}


def match_names(frame, known, real):
    choices = sorted(set(real.values()), key=str.casefold)
    matched, unknown = {}, set()

    def fix(name):
        written = str(name).strip()
        area = real.get(key(written)) or by_words(written, choices) or known.get(key(written))
        if area is None:
            unknown.add(written)
            return written
        if area != written:
            matched[written] = area
        return area

    if frame.empty:
        return frame, matched, []
    frame = frame.assign(process=frame["process"].map(fix))
    frame = frame.groupby(["process", "day"], as_index=False)["pieces"].max()
    return frame, matched, sorted(unknown, key=str.casefold)


def doomed_spellings(stored_names, rows, aliases):
    stored = {}
    for name in stored_names:
        stored.setdefault(key(name), set()).add(name)
    also = defaultdict(set)
    for written, area in (aliases or {}).items():
        also[key(area)].add(key(written))
    return [(other, day) for process, day, _pieces in rows
            for wanted in {key(process)} | also[key(process)] for other in stored.get(wanted, ()) if other != process]


def allowed_keys(names):
    return None if names is None else {key(n) for n in names}

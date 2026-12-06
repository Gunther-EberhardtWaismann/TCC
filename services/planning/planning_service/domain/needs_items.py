from dataclasses import dataclass

from .needs_demand import excluded_text
from .needs_limits import limits_of
from .needs_settings import DEFAULT

VALVES = "VALVULAS"
DISCS = "DISCOS"
CHAIN_LENGTH = 4


@dataclass(frozen=True)
class ItemSources:
    kids: dict
    descriptions: dict
    tn: dict
    universe: frozenset


def family_of(description, words=DEFAULT.family_words):
    up = (description or "").upper().strip()
    return next((name for word, name in words if up.startswith(word)), "")


def single_series(info):
    types = info["types"] if info else ()
    return next(iter(types)) if len(types) == 1 else ""


def merged_children(pairs, dependent):
    kids = {}
    for parent, component in pairs:
        found = kids.setdefault(parent, [])
        if component not in found:
            found.append(component)
    for parent, components in dependent.items():
        found = kids.setdefault(parent, [])
        for component in sorted(components):
            if component not in found:
                found.append(component)
    return kids


def first_descriptions(*sources):
    found = {}
    for rows in sources:
        for material, text in rows:
            if text and not found.get(material):
                found[material] = text
    return found


def pick(sources, parent, family, settings=DEFAULT):
    options = sources.kids.get(parent, [])
    if len(options) > 1:
        like = [k for k in options if family_of(sources.descriptions.get(k, ""), settings.family_words) == family
                or excluded_text(sources.descriptions.get(k, ""), settings.excluded_texts)]
        options = like or options
    if len(options) == 1:
        return options[0]
    with_children = [k for k in options if sources.kids.get(k)]
    return with_children[0] if with_children else None


def valve_of(sources, stock, material, settings=DEFAULT):
    frontier = [material]
    for _level in range(settings.valve_depth):
        following = []
        for code in frontier:
            for kid in sources.kids.get(code, []):
                if (family_of(sources.descriptions.get(kid, ""), settings.family_words) == VALVES
                        and stock.has_position(kid, settings.valve_positions)):
                    return kid
                following.append(kid)
        frontier = following
    return None


def chain_of(sources, stock, material, family, settings=DEFAULT):
    if family == VALVES:
        chain = [valve_of(sources, stock, material, settings) or material]
    else:
        chain, current = [], material
        for _level in range(CHAIN_LENGTH):
            following = pick(sources, current, family, settings)
            if not following:
                break
            chain.append(following)
            current = following
    return chain + [None] * (CHAIN_LENGTH - len(chain))


def build_items(sources, stock, series, limits, settings=DEFAULT):
    items = []
    for material in sorted(sources.universe):
        description = sources.descriptions.get(material, "")
        family = family_of(description, settings.family_words)
        if not family or excluded_text(description, settings.excluded_texts):
            continue
        chain = chain_of(sources, stock, material, family, settings)
        low, high = limits_of(material, chain, limits)
        items.append({"material": material, "family": family, "osu1": chain[0], "osu2": chain[1], "osu3": chain[2],
                      "osu4": chain[3], "min_qty": low, "max_qty": high, "description": description,
                      "tn": sources.tn.get(material) or "",
                      "disc_type": single_series(series.get(material)) if family == DISCS else ""})
    return items

import re
from dataclasses import dataclass
from types import MappingProxyType

from .sequencing_rules import DEFAULT_STAGES, Stages, matches_process, normalize_text, stages_of

SERIES = ("3X", "5X")
SLASH = re.compile(r"/\s*(\d)")
DISC_WORDS = ("DISCO", "SWASH", "BASCULANTE")
SWASH_WORDS = ("BASCULANTE", "SWASH", "DISCOBASC")
STAGES = ("pre_machined", "treated")
DIGIT_SERIES = MappingProxyType({"3": "3X", "5": "5X"})
SOURCE_TABLES = ("bom_links", "material_routings", "requirements", "material_descriptions", "materials")
WORD_KEYS = ("sap.disc_words", "sap.swash_words", "sequencing.machined_words", "sequencing.treated_words")


@dataclass(frozen=True)
class DiscWords:
    discs: tuple = DISC_WORDS
    swash: tuple = SWASH_WORDS
    stages: Stages = DEFAULT_STAGES


DEFAULT_WORDS = DiscWords()


def words_of(values):
    return DiscWords(tuple(normalize_text(w) for w in values["sap.disc_words"]),
                     tuple(normalize_text(w) for w in values["sap.swash_words"]), stages_of(values))


def slash_digit(description):
    found = SLASH.search(description or "")
    return found.group(1) if found else ""


def is_disc(description, words=DEFAULT_WORDS):
    text = normalize_text(description)
    return any(w in text for w in words.discs)


def is_swash(description, words=DEFAULT_WORDS):
    text = normalize_text(description)
    return any(w in text for w in words.swash) and not text.startswith("TAMPA")


def is_intermediate(description, words=DEFAULT_WORDS):
    return matches_process(description, STAGES, words.stages)


def disc_type(description, words=DEFAULT_WORDS):
    if not is_disc(description, words):
        return ""
    return DIGIT_SERIES.get(slash_digit(description), "")


def sort_key(types):
    return "".join(sorted(types or ()))


def label(types):
    return "/".join(s for s in SERIES if s in (types or ()))


def own_series(descriptions, words=DEFAULT_WORDS):
    own, blocked = {}, set()
    for code, text in descriptions.items():
        if not is_disc(text, words):
            continue
        series = disc_type(text, words)
        if series:
            own[code] = series
        elif slash_digit(text):
            blocked.add(code)
    return own, blocked


def graph(relations):
    children, parents = {}, {}
    for parent, component in relations:
        children.setdefault(parent, []).append(component)
        parents.setdefault(component, []).append(parent)
    return children, parents


class FlowClassifier:

    def __init__(self, descriptions, relations, words=DEFAULT_WORDS):
        self.own, self.blocked = own_series(descriptions, words)
        self.result = {code: {"types": frozenset([series]), "source": "description", "from": code}
                       for code, series in self.own.items()}
        self.children, self.parents = graph(relations)
        codes = set(self.children) | set(self.parents)
        self.swash = {c: is_swash(descriptions.get(c, ""), words) for c in codes}
        self.inter = {c: self.swash[c] and is_intermediate(descriptions.get(c, ""), words) for c in codes}

    def give(self, code, types, source, origin):
        if code in self.own or code in self.blocked:
            return False
        current = self.result.get(code)
        if current is None:
            self.result[code] = {"types": frozenset(types), "source": source, "from": origin}
            return True
        merged = current["types"] | frozenset(types)
        if merged == current["types"]:
            return False
        current["types"] = merged
        return True

    def downwards(self):
        queue = list(self.result)
        while queue:
            code = queue.pop()
            types = self.result[code]["types"]
            for comp in self.children.get(code, ()):
                if (self.swash.get(comp) or self.inter.get(code)) and \
                        self.give(comp, types, "down", self.result[code]["from"]):
                    queue.append(comp)

    def upwards(self):
        queue = list(self.result)
        while queue:
            code = queue.pop()
            types = self.result[code]["types"]
            for par in self.parents.get(code, ()):
                if self.swash.get(par) and (par not in self.result or self.result[par]["source"] == "up") and \
                        self.give(par, types, "up", self.result[code]["from"]):
                    queue.append(par)

    def classify(self):
        self.downwards()
        self.upwards()
        return self.result


def classify_flow(descriptions, relations, words=DEFAULT_WORDS):
    own, _blocked = own_series(descriptions, words)
    if not own and not any(is_swash(t, words) for t in descriptions.values()):
        return {}
    return FlowClassifier(descriptions, relations, words).classify()

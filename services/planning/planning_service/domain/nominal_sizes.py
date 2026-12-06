import re
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType

from relowisa_shared.parameters import DEFAULTS

SOURCE_DESCRIPTION = "description"
SOURCE_VNO = "vno"
SOURCE_INHERITED = "inherited"
MODEL_RE = re.compile(r"A10[VFC][^\d]{0,10}(\d+)")
SLASH_RE = re.compile(r"(\d+)\s*/")
A10_RE = re.compile(r"A10[VFC]")
NUMBER_RE = re.compile(r"(?<!\d)(\d+)(?!\d)")
MAX_DEPTH = 25


@dataclass(frozen=True)
class SizeRules:
    nominal: tuple
    other: object
    vno: object

    @property
    def sizes(self):
        return tuple(sorted(self.nominal))


def rules_of(values=DEFAULTS):
    return SizeRules(tuple(int(n) for n in values["sap.nominal_sizes"]),
                     MappingProxyType({int(a): int(b) for a, b in values["sap.other_sizes"]}),
                     MappingProxyType({int(a): int(b) for a, b in values["sap.vno_sizes"]}))


def sizes_of(values=DEFAULTS):
    return rules_of(values).sizes


DEFAULT_RULES = rules_of()


def size_of(number, vno, rules=DEFAULT_RULES):
    if vno:
        return rules.vno.get(number)
    if number in rules.nominal:
        return number
    return rules.other.get(number)


def first_size(pattern, text, vno, rules=DEFAULT_RULES):
    for found in pattern.finditer(text):
        size = size_of(int(found.group(1)), vno, rules)
        if size:
            return size
    return None


def parse_nominal_size(description, rules=DEFAULT_RULES):
    text = (description or "").upper()
    vno = "VNO" in text or "CNO" in text
    source = SOURCE_VNO if vno else SOURCE_DESCRIPTION
    size = first_size(MODEL_RE, text, vno, rules) or first_size(SLASH_RE, text, vno, rules)
    if not size and A10_RE.search(text):
        size = first_size(NUMBER_RE, text, vno, rules)
    return (size, source) if size else (None, "")


def inherited(material, own, parents):
    seen, level = {material}, [material]
    for _depth in range(MAX_DEPTH):
        level = sorted({p for m in level for p in parents.get(m, ()) if p not in seen})
        if not level:
            return None
        seen.update(level)
        found = [(m, own[m][0]) for m in level if m in own]
        if found:
            size = Counter(s for _m, s in found).most_common(1)[0][0]
            origin = next(m for m, s in found if s == size)
            return size, SOURCE_INHERITED, origin
    return None


def assign_nominal_sizes(routed, descriptions, parents, rules=DEFAULT_RULES):
    own = {}
    for material in routed:
        size, source = parse_nominal_size(descriptions.get(material, ""), rules)
        if size:
            own[material] = (size, source)
    result = {m: (size, source, "") for m, (size, source) in own.items()}
    for material in routed:
        if material not in result:
            found = inherited(material, own, parents)
            if found:
                result[material] = found
    return result


def size_choice(value, sizes=DEFAULT_RULES.sizes):
    return value if value in sizes else 0

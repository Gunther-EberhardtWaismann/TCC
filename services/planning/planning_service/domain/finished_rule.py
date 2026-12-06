import fnmatch
import re
from dataclasses import dataclass, field
from types import MappingProxyType

from .sequencing_rules import WIP_EXPRESSIONS, normalize_text

KEYS = ("finished_prefixes", "finished_strip_letters", "finished_patterns", "finished_wip_words", "finished_always",
        "finished_never")
DEFAULT_PREFIXES = ("90", "91")
SEPARATORS = re.compile(r"[\s,;]+")
LINES = re.compile(r"[\r\n,;]+")
PREFIX = re.compile(r"^[A-Z0-9][A-Z0-9._/-]{0,19}$")
CODE = re.compile(r"^[A-Z0-9][A-Z0-9._/-]{0,39}$")
PATTERN = re.compile(r"^[A-Z0-9*?._/ -]{1,40}$")
LIMITS = MappingProxyType({"prefixes": 30, "patterns": 30, "wip_words": 60, "always": 500, "never": 500})
FINISHED = "finished"
NOT_FINISHED = "not_finished"


@dataclass(frozen=True)
class Verdict:
    finished: bool
    reason: str
    detail: str = ""


@dataclass(frozen=True)
class FinishedRule:
    prefixes: tuple = DEFAULT_PREFIXES
    strip_letters: bool = True
    patterns: tuple = ()
    wip_words: tuple = WIP_EXPRESSIONS
    always: frozenset = frozenset()
    never: frozenset = frozenset()
    matchers: tuple = field(default=(), compare=False, repr=False)
    plain_words: tuple = field(default=(), compare=False, repr=False)

    def code(self, material):
        return str(material or "").strip().upper()

    def number(self, code):
        return re.sub(r"^[^0-9]+", "", code) if self.strip_letters else code

    def wip_word(self, descriptions):
        for text in descriptions:
            if not text:
                continue
            plain = normalize_text(text)
            for word, normalized in zip(self.wip_words, self.plain_words):
                if normalized and normalized in plain:
                    return word
        return ""

    def explain(self, material, *descriptions):
        code = self.code(material)
        if not code:
            return Verdict(False, "empty")
        number = self.number(code)
        if code in self.never or number in self.never:
            return Verdict(False, "never", code)
        if code in self.always or number in self.always:
            return Verdict(True, "always", code)
        word = self.wip_word(descriptions)
        if word:
            return Verdict(False, "wip", word)
        prefix = next((p for p in self.prefixes if number.startswith(p)), "")
        if prefix:
            return Verdict(True, "prefix", prefix)
        pattern = next((p for p, m in zip(self.patterns, self.matchers) if m.match(code)), "")
        if pattern:
            return Verdict(True, "pattern", pattern)
        return Verdict(False, "none", number)

    def is_finished(self, material, *descriptions):
        return self.explain(material, *descriptions).finished


def make(prefixes=DEFAULT_PREFIXES, strip_letters=True, patterns=(), wip_words=WIP_EXPRESSIONS, always=(), never=()):
    patterns = tuple(patterns)
    wip_words = tuple(wip_words)
    return FinishedRule(prefixes=tuple(prefixes), strip_letters=bool(strip_letters), patterns=patterns,
                        wip_words=wip_words, always=frozenset(always), never=frozenset(never),
                        matchers=tuple(re.compile(fnmatch.translate(p)) for p in patterns),
                        plain_words=tuple(normalize_text(w) for w in wip_words))


DEFAULT = make()


def items(text, splitter=LINES):
    seen = []
    for part in splitter.split(str(text or "")):
        value = " ".join(part.split()).upper()
        if value and value not in seen:
            seen.append(value)
    return seen


def from_settings(values):
    def listed(key, default, splitter=LINES):
        return tuple(items(values[key], splitter)) if key in values and values[key] is not None else default

    strip = str(values.get("finished_strip_letters", "1")).strip() not in ("0", "false", "no", "")
    return make(prefixes=listed("finished_prefixes", DEFAULT_PREFIXES, SEPARATORS), strip_letters=strip,
                patterns=listed("finished_patterns", ()), wip_words=listed("finished_wip_words", WIP_EXPRESSIONS),
                always=listed("finished_always", (), SEPARATORS), never=listed("finished_never", (), SEPARATORS))


def to_settings(rule):
    return {"finished_prefixes": ", ".join(rule.prefixes), "finished_strip_letters": "1" if rule.strip_letters else "0",
            "finished_patterns": "\n".join(rule.patterns), "finished_wip_words": "\n".join(rule.wip_words),
            "finished_always": "\n".join(sorted(rule.always)), "finished_never": "\n".join(sorted(rule.never))}


TOO_MANY = MappingProxyType({"prefixes": "Too many prefixes", "patterns": "Too many expressions",
                             "wip_words": "Too many words", "always": "Too many materials always finished",
                             "never": "Too many materials never finished"})


def too_many(name, count, problems):
    if count > LIMITS[name]:
        problems.append((TOO_MANY[name], f"{count} / {LIMITS[name]}"))


def checked(name, values, pattern, problems, label):
    bad = [v for v in values if not pattern.match(v)]
    if bad:
        problems.append((label, ", ".join(bad[:5])))
    too_many(name, len(values), problems)
    return [v for v in values if pattern.match(v)][:LIMITS[name]]


def parse(prefixes, strip_letters, patterns, wip_words, always, never):
    problems = []
    prefix_list = checked("prefixes", items(prefixes, SEPARATORS), PREFIX, problems, "Invalid prefix")
    pattern_list = checked("patterns", items(patterns), PATTERN, problems, "Invalid expression")
    only_wildcards = [p for p in pattern_list if len(p.replace("*", "").replace("?", "").strip()) < 2]
    if only_wildcards:
        problems.append(("An expression needs at least two letters or digits", ", ".join(only_wildcards)))
    words = [w for w in items(wip_words) if 2 <= len(w) <= 40]
    too_many("wip_words", len(words), problems)
    always_list = checked("always", items(always, SEPARATORS), CODE, problems, "Invalid material code")
    never_list = checked("never", items(never, SEPARATORS), CODE, problems, "Invalid material code")
    both = sorted(set(always_list) & set(never_list))
    if both:
        problems.append(("A material cannot be in both lists", ", ".join(both[:5])))
    if not prefix_list and not pattern_list and not always_list:
        problems.append(("Give at least one prefix, expression or material that is always finished", ""))
    rule = make(prefix_list, strip_letters, pattern_list, words[:LIMITS["wip_words"]], always_list, never_list)
    return rule, problems


def counts(rule, rows):
    finished = sum(1 for row in rows if rule.is_finished(row[0], *row[1:]))
    return {"finished": finished, "total": len(rows)}


def changes(old, new, rows):
    gained, lost = [], []
    for row in rows:
        before, after = old.is_finished(row[0], *row[1:]), new.is_finished(row[0], *row[1:])
        if after and not before:
            gained.append(row[0])
        elif before and not after:
            lost.append(row[0])
    return gained, lost

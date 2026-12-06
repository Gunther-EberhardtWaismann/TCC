import importlib
import json
import re
import threading
from dataclasses import dataclass, field

from . import catalog
from .languages import CODES, JS_STRINGS, MONTHS, WEEKDAYS

PLACEHOLDER = re.compile(r"\{(\w+)\}")
WORDY = re.compile(r"[A-Za-z]{3}")


@dataclass
class Tables:
    catalog: dict = field(default_factory=dict)
    patterns: dict = field(default_factory=dict)
    templates: dict = field(default_factory=dict)
    words: dict = field(default_factory=dict)


def load_rows():
    return catalog.ROWS, catalog.GB


def pattern_entry(en, text):
    names = PLACEHOLDER.findall(en)
    regex = "^" + re.sub(r"\\\{(\w+)\\\}", r"(?P<\1>.+?)", re.escape(en)) + "$"
    return re.compile(regex, re.S), text, en, names


def build_tables(rows, british):
    tables = Tables()
    for code in CODES:
        tables.catalog[code] = {}
        tables.patterns[code] = []
        tables.templates[code] = {}

    def add(code, en, text):
        if "{" in en:
            tables.patterns[code].append(pattern_entry(en, text))
            tables.templates[code][en] = text
        else:
            tables.catalog[code][en] = text

    for en, pt, es, de in rows:
        for code, text in (("pt-BR", pt), ("es-ES", es), ("de-DE", de)):
            if text:
                add(code, en, text)
    for en, gb in british.items():
        add("en-GB", en, gb)
    for code in CODES:
        tables.patterns[code].sort(key=lambda item: -len(item[2]))
        tables.words[code] = word_tokens(code)
    return tables


def word_tokens(code):
    pairs = {}
    for i, name in enumerate(MONTHS["en-GB"]):
        pairs[name] = MONTHS[code][i]
    for i, name in enumerate(WEEKDAYS["en-GB"]):
        pairs[name] = WEEKDAYS[code][i]
    regex = re.compile(r"\b(" + "|".join(sorted(pairs, key=len, reverse=True)) + r")\b")
    return regex, pairs


class Translator:

    def __init__(self, loader=load_rows):
        self._loader = loader
        self._lock = threading.Lock()
        self._tables = None

    def tables(self):
        with self._lock:
            if self._tables is None:
                self._tables = build_tables(*self._loader())
            return self._tables

    def reload(self):
        importlib.reload(catalog)
        with self._lock:
            self._tables = None

    def translate(self, text, code):
        tables = self.tables()
        key = " ".join(text.split())
        if not key:
            return text
        found = tables.catalog[code].get(key)
        if found is None:
            for regex, template, _, names in tables.patterns[code]:
                m = regex.match(key)
                if m:
                    values = {n: self.translate(m.group(n), code) if WORDY.search(m.group(n)) else m.group(n)
                              for n in names}
                    found = template.format(**values)
                    break
        if found is None:
            if code == "en-GB":
                return text
            regex, pairs = tables.words[code]
            replaced = regex.sub(lambda m: pairs[m.group(1)], key)
            if replaced == key:
                return text
            found = replaced
        lead = text[:len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()):]
        return lead + found + trail

    def text(self, text, code, **values):
        tables = self.tables()
        found = tables.catalog[code].get(text)
        if found is None:
            found = tables.templates[code].get(text, text)
        if values:
            found = found.format(**values)
        return found

    def script_texts(self, code):
        tables = self.tables()
        return json.dumps({s: tables.catalog[code].get(s) or tables.templates[code].get(s, s) for s in JS_STRINGS},
                          ensure_ascii=False)


TRANSLATOR = Translator()

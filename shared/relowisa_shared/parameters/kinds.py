import re
import unicodedata
from dataclasses import dataclass

INTEGER = "int"
NUMBER = "number"
WORDS = "words"
NUMBERS = "numbers"
PAIRS = "pairs"
TEXT = "text"
KINDS = (INTEGER, NUMBER, WORDS, NUMBERS, PAIRS, TEXT)
LISTS = (WORDS, NUMBERS, PAIRS)
ITEMS = re.compile(r"[\r\n,;]+")
LINES = re.compile(r"[\r\n]+")
CODE = r"[A-Z0-9][A-Z0-9._/&+-]*"
WORD = r"[A-Za-zÀ-ÿ0-9&.+/()_-][A-Za-zÀ-ÿ0-9&.+/()_ -]*"


@dataclass(frozen=True)
class Parameter:
    key: str
    kind: str
    default: object
    label: str
    hint: str = ""
    unit: str = ""
    low: float = 0
    high: float = 0
    step: float = 1
    most: int = 0
    longest: int = 40
    pattern: str = ""
    upper: bool = True
    empty: bool = False
    lines: bool = False
    key_pattern: str = ""


@dataclass(frozen=True)
class Section:
    key: str
    title: str
    intro: str
    pages: tuple
    parameters: tuple
    checks: tuple = ()


def plain_upper(text):
    return unicodedata.normalize("NFC", " ".join(str(text or "").split())).upper()


def clean_word(parameter, text):
    text = " ".join(str(text or "").split())
    return plain_upper(text) if parameter.upper else text


def number_text(value):
    value = float(value)
    return str(int(value)) if value == int(value) else ("%.4f" % value).rstrip("0").rstrip(".")


def limits_text(parameter):
    return f"{number_text(parameter.low)} – {number_text(parameter.high)}"


def text_of(parameter, value):
    if parameter.kind == PAIRS:
        return "\n".join(f"{left} = {right}" for left, right in value)
    if parameter.kind == NUMBERS:
        return ", ".join(str(v) for v in value)
    if parameter.kind == WORDS:
        return "\n".join(value) if parameter.lines else ", ".join(value)
    if parameter.kind in (INTEGER, NUMBER):
        return number_text(value)
    return str(value)


def scalar(parameter, raw):
    text = str(raw or "").strip().replace(" ", "").replace(",", ".")
    try:
        value = float(text)
    except ValueError:
        return None, "number"
    if parameter.kind == INTEGER:
        if value != int(value):
            return None, "whole"
        value = int(value)
    if not parameter.low <= value <= parameter.high:
        return None, "range"
    return value, ""


def word_list(parameter, raw):
    splitter = LINES if parameter.lines else ITEMS
    found = []
    for piece in splitter.split(str(raw or "")):
        word = clean_word(parameter, piece)
        if not word:
            continue
        if len(word) > parameter.longest or (parameter.pattern and not re.fullmatch(parameter.pattern, word)):
            return None, "word", word
        if word not in found:
            found.append(word)
    return tuple(found), "", ""


def number_list(parameter, raw):
    found = []
    for piece in ITEMS.split(str(raw or "")):
        piece = piece.strip()
        if not piece:
            continue
        if not piece.isdigit() or not parameter.low <= int(piece) <= parameter.high:
            return None, "item", piece
        if int(piece) not in found:
            found.append(int(piece))
    return tuple(sorted(found)), "", ""


def pair_list(parameter, raw):
    found, seen = [], set()
    for line in LINES.split(str(raw or "")):
        if not line.strip():
            continue
        if "=" not in line:
            return None, "pair", line.strip()
        left, right = (" ".join(side.split()) for side in line.split("=", 1))
        right = plain_upper(right)
        left = plain_upper(left) if parameter.upper else left
        if not left or not right or len(left) > parameter.longest or len(right) > parameter.longest:
            return None, "pair", line.strip()
        if parameter.pattern and not re.fullmatch(parameter.pattern, right):
            return None, "pair", line.strip()
        if parameter.key_pattern and not re.fullmatch(parameter.key_pattern, left):
            return None, "pair", line.strip()
        if left not in seen:
            seen.add(left)
            found.append((left, right))
    return tuple(found), "", ""


def listed(parameter, raw):
    reader = {WORDS: word_list, NUMBERS: number_list, PAIRS: pair_list}[parameter.kind]
    value, problem, detail = reader(parameter, raw)
    if problem:
        return None, problem, detail
    if not value and not parameter.empty:
        return None, "empty", ""
    if parameter.most and len(value) > parameter.most:
        return None, "many", str(parameter.most)
    return value, "", ""


def parse(parameter, raw):
    if parameter.kind in LISTS:
        return listed(parameter, raw)
    if parameter.kind == TEXT:
        text = clean_word(parameter, raw)
        if not text and not parameter.empty:
            return None, "empty", ""
        if len(text) > parameter.longest or (text and parameter.pattern and not re.fullmatch(parameter.pattern, text)):
            return None, "word", text
        return text, "", ""
    value, problem = scalar(parameter, raw)
    return value, problem, limits_text(parameter) if problem else ""


def decoded(parameter, stored):
    if stored in (None, ""):
        return parameter.default
    value, problem, _detail = parse(parameter, stored)
    return parameter.default if problem else value


def problem_text(parameter, problem, detail):
    low, high = number_text(parameter.low), number_text(parameter.high)
    if problem == "number":
        return f"Type a number from {low} to {high}."
    if problem == "whole":
        return f"Type a whole number from {low} to {high}."
    if problem == "range":
        return f"Use a value from {low} to {high}."
    if problem == "empty":
        return "Fill in at least one value."
    if problem == "many":
        return f"Use at most {detail} values."
    if problem == "item":
        return f"Use whole numbers from {low} to {high}: {detail}"
    if problem == "pair":
        return f"Write each line as name = value: {detail}"
    return f"Value not accepted: {detail}"

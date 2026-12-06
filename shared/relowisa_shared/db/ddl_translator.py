import re

from .config import COLLATION, KEY_BYTES, NOCASE
from .sql_lexer import close_paren, split_top, unmask

TYPE_RE = re.compile(r"^(\"?[\w]+\"?|\x00\d+\x00)\s*([A-Za-z]+(?:\s*\([^)]*\))?)?(.*)$", re.S)


def column_definition(definition, keyed, lit, key_len=255):
    m = TYPE_RE.match(definition.strip())
    if not m:
        return definition, None, False
    name, typ, rest = m.group(1), (m.group(2) or ""), m.group(3)
    if typ.upper() in ("PRIMARY", "NOT", "DEFAULT", "UNIQUE", "CHECK", "REFERENCES", "COLLATE", "NULL"):
        rest = " " + typ + rest
        typ = ""
    bare = unmask(name, lit).strip('"').strip("`")
    base = typ.split("(")[0].strip().upper()
    rest_up = rest.upper()
    is_key = bare in keyed or "PRIMARY KEY" in rest_up or re.search(r"\bUNIQUE\b", rest_up)
    is_text = False
    if base in ("INTEGER", "INT", "BIGINT", "SMALLINT", "TINYINT", "MEDIUMINT"):
        new = "BIGINT"
        if "PRIMARY KEY" in rest_up and "AUTO" not in rest_up and "CHECK" not in rest_up:
            rest = re.sub(r"\bAUTOINCREMENT\b", "", rest, flags=re.I)
            rest = re.sub(r"PRIMARY\s+KEY", "PRIMARY KEY AUTO_INCREMENT", rest, count=1, flags=re.I)
    elif base in ("REAL", "FLOAT", "DOUBLE", "NUMERIC", "DECIMAL"):
        new = "DOUBLE"
    elif base in ("BOOLEAN", "BOOL"):
        new = "BOOLEAN"
    elif base == "BLOB":
        new = "LONGBLOB"
    else:
        is_text = True
        new = "VARCHAR(%d)" % key_len if is_key else "LONGTEXT"
    rest = re.sub(r"\bAUTOINCREMENT\b", "AUTO_INCREMENT", rest, flags=re.I)
    rest = re.sub(r"\bREFERENCES\s+\S+\s*(\([^)]*\))?(\s+ON\s+(DELETE|UPDATE)\s+(CASCADE|SET\s+NULL|RESTRICT|NO\s+ACTION"
                  r"|SET\s+DEFAULT))*", "", rest, flags=re.I)
    rest = re.sub(r"\bCOLLATE\s+NOCASE\b", "COLLATE " + NOCASE, rest, flags=re.I)
    if is_text:
        rest = re.sub(r"\bDEFAULT\s+CURRENT_TIMESTAMP\b", "DEFAULT (DATE_FORMAT(UTC_TIMESTAMP(), '%Y-%m-%d %H:%i:%s'))",
                      rest, flags=re.I)
        rest = re.sub(r"\bDEFAULT\s+CURRENT_DATE\b", "DEFAULT (DATE_FORMAT(UTC_DATE(), '%Y-%m-%d'))", rest, flags=re.I)
    if new in ("LONGTEXT", "LONGBLOB"):
        rest = re.sub(r"\bDEFAULT\s+(\x00\d+\x00|-?\d+(?:\.\d+)?)", r"DEFAULT (\1)", rest, flags=re.I)
    if not name.startswith(("\"", "\x00")):
        name = '"%s"' % name
    return "%s %s%s" % (name, new, rest), bare, is_text


def create_table(masked, lit):
    m = re.match(r"^(\s*CREATE\s+)(TEMP(?:ORARY)?\s+)?(TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?\S+\s*)\(", masked, re.I)
    if not m:
        return masked
    open_at = m.end() - 1
    close_at = close_paren(masked, open_at)
    body = masked[open_at + 1:close_at]
    tail = masked[close_at + 1:]
    tail = re.sub(r"\bWITHOUT\s+ROWID\b|\bSTRICT\b", "", tail, flags=re.I).strip().rstrip(";")
    items = [x.strip() for x in split_top(body) if x.strip()]
    keyed_sets = []
    for item in items:
        km = re.match(r"^(?:CONSTRAINT\s+\S+\s+)?(PRIMARY\s+KEY|UNIQUE)\s*\((.*)\)", item, re.I | re.S)
        if km:
            keyed_sets.append([unmask(c.strip().split()[0], lit).strip('"') for c in split_top(km.group(2))])
    types = {}
    for item in items:
        if not re.match(r"^(CONSTRAINT|PRIMARY|UNIQUE|CHECK|FOREIGN)\b", item, re.I):
            tm = TYPE_RE.match(item)
            if tm:
                types[unmask(tm.group(1), lit).strip('"')] = (tm.group(2) or "TEXT").split("(")[0].upper()
    lengths = {}
    for cols in keyed_sets:
        texts = [c for c in cols if types.get(c, "TEXT") not in ("INTEGER", "INT", "BIGINT", "REAL", "BOOLEAN",
                                                                  "FLOAT", "DOUBLE", "NUMERIC")]
        others = len(cols) - len(texts)
        if texts:
            each = min(255, (KEY_BYTES - 8 * others) // 4 // len(texts))
            for c in texts:
                lengths[c] = min(lengths.get(c, 255), each)
    keyed = {c for cols in keyed_sets for c in cols}
    out = []
    for item in items:
        if re.match(r"^(CONSTRAINT\s+\S+\s+)?(PRIMARY|UNIQUE|CHECK)\b", item, re.I):
            out.append(re.sub(r"\s+ON\s+CONFLICT\s+\w+", "", item, flags=re.I))
        elif re.match(r"^(CONSTRAINT\s+\S+\s+)?FOREIGN\b", item, re.I):
            continue
        else:
            name = TYPE_RE.match(item)
            bare = unmask(name.group(1), lit).strip('"') if name else None
            out.append(column_definition(item, keyed, lit, lengths.get(bare, 255))[0])
    temp = "TEMPORARY " if m.group(2) else ""
    return "%s%s%s(\n    %s\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=%s" % (
        m.group(1), temp, m.group(3), ",\n    ".join(out), COLLATION)

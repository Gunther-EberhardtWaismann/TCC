import re


def split_statements(script):
    out, buf = [], []
    for kind, text in tokenize(script):
        if kind == "code" and ";" in text:
            pieces = text.split(";")
            for piece in pieces[:-1]:
                buf.append(piece)
                stmt = "".join(buf).strip()
                if stmt:
                    out.append(stmt)
                buf = []
            buf.append(pieces[-1])
        elif kind != "comment":
            buf.append(text)
    stmt = "".join(buf).strip()
    if stmt:
        out.append(stmt)
    return out


def tokenize(sql):
    i, n, start = 0, len(sql), 0
    while i < n:
        c = sql[i]
        if c in "'\"`":
            if start < i:
                yield "code", sql[start:i]
            j = i + 1
            while j < n:
                if sql[j] == c:
                    if j + 1 < n and sql[j + 1] == c:
                        j += 2
                        continue
                    break
                j += 1
            yield ("str" if c == "'" else "ident"), sql[i:j + 1]
            i = start = j + 1
            continue
        if c == "-" and sql.startswith("--", i):
            if start < i:
                yield "code", sql[start:i]
            j = sql.find("\n", i)
            j = n if j < 0 else j
            yield "comment", sql[i:j]
            i = start = j
            continue
        if c == "/" and sql.startswith("/*", i):
            if start < i:
                yield "code", sql[start:i]
            j = sql.find("*/", i + 2)
            j = n if j < 0 else j + 2
            yield "comment", sql[i:j]
            i = start = j
            continue
        i += 1
    if start < n:
        yield "code", sql[start:]


def split_top(text, sep=","):
    parts, depth, buf = [], 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == sep and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def close_paren(text, open_at):
    depth = 0
    for i in range(open_at, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    return -1


def mask(sql):
    literals, out = [], []
    for kind, text in tokenize(sql):
        if kind == "code":
            out.append(text)
        elif kind == "comment":
            out.append(" ")
        else:
            if kind == "ident" and text.startswith("`"):
                text = '"' + text[1:-1].replace('"', '""') + '"'
            literals.append(text)
            out.append("\x00%d\x00" % (len(literals) - 1))
    return "".join(out), literals


def unmask(masked, literals):
    return re.sub(r"\x00(\d+)\x00", lambda m: literals[int(m.group(1))], masked)


def literal(literals, token):
    m = re.fullmatch(r"\s*\x00(\d+)\x00\s*", token)
    if not m:
        return None
    text = literals[int(m.group(1))]
    return text[1:-1].replace("''", "'") if text.startswith("'") else None


def rewrite_calls(masked, name, fn):
    pattern = re.compile(r"\b%s\s*\(" % name, re.I)
    pos = 0
    while True:
        m = pattern.search(masked, pos)
        if not m:
            return masked
        open_at = m.end() - 1
        close_at = close_paren(masked, open_at)
        if close_at < 0:
            return masked
        args = split_top(masked[open_at + 1:close_at])
        new = fn(args)
        if new is None:
            pos = m.end()
            continue
        masked = masked[:m.start()] + new + masked[close_at + 1:]
        pos = m.start() + len(new)

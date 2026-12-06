import re

from relowisa_shared.parameters import DEFAULTS

VIEWS = ("tree", "relations")


def parse_terms(text):
    terms = []
    for term in re.split(r"[\s,;]+", text or ""):
        term = term.strip().upper()
        if term and term not in terms:
            terms.append(term)
    return terms[:200]


def disc_choice(value):
    value = (value or "").upper()
    if value in ("5X", "3X"):
        return value
    return "any" if value.lower() == "any" else ""


def hierarchy(root, edges, down, limit=DEFAULTS["lists.bom_rows"], deepest=DEFAULTS["lists.bom_depth"]):
    rows, paths, truncated = [], [], False
    stack = [(root, 0, None, (root,))]
    while stack:
        code, depth, edge, path = stack.pop()
        if len(rows) >= limit:
            truncated = True
            break
        nxt = [] if depth >= deepest else edges.get(code, [])
        rows.append({"code": code, "depth": depth, "edge": edge, "leaf": not nxt})
        valid = []
        for r in nxt:
            other = r["component"] if down else r["parent_material"]
            if other in path:
                continue
            valid.append((other, r))
        if not valid:
            paths.append(path)
        for other, r in reversed(valid):
            stack.append((other, depth + 1, r, path + (other,)))
    return rows, paths, truncated


def paged(items, page, per_page):
    total = len(items)
    pages = (total + per_page - 1) // per_page
    page = min(page, pages) if pages else 1
    return items[(page - 1) * per_page:page * per_page], page, pages, total


def processes_of(heads, centers):
    result = {}
    for material, group_no, group_counter in heads:
        entry = result.setdefault(material, {"group_no": group_no, "group_counter": group_counter, "alternatives": 0,
                                             "operations": 0, "work_centers": []})
        entry["alternatives"] += 1
    for material, group_no, group_counter, work_center in centers:
        entry = result.get(material)
        if entry and entry["group_no"] == group_no and entry["group_counter"] == group_counter:
            entry["operations"] += 1
            if work_center and work_center not in entry["work_centers"]:
                entry["work_centers"].append(work_center)
    return result


def missing_rows(described, roles, hints):
    found = {}
    for label, codes in roles:
        for code in codes:
            if code and code not in described:
                found.setdefault(code, []).append(label)
    return [{"material": code, "used_as": ", ".join(labels),
             "routing_text": " ".join(str(hints.get(code, "")).split())} for code, labels in sorted(found.items())]


def with_md04_detail(code, components, used_in, md04):
    listed = {c["component"] for c in components}
    components = components + [{"group_counter": "", "operation_no": None, "work_center_id": None,
                                "work_center": None, "component": c, "quantity": None, "unit": "", "item_no": "",
                                "source": "md04"} for c in sorted(md04.get(code, ())) if c not in listed]
    listed = {u["parent_material"] for u in used_in}
    used_in = used_in + [{"parent_material": p, "operation_no": None, "quantity": None, "unit": "",
                          "work_center": None, "source": "md04"}
                         for p in sorted(p for p, found in md04.items() if code in found) if p not in listed]
    return components, used_in


def disc_summary(classified, series):
    return {"total": len(classified),
            "per_series": [(s, sum(1 for v in classified.values() if s in v["types"])) for s in series],
            "inherited": sum(1 for v in classified.values() if v["source"] != "description")}

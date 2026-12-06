from collections import defaultdict

from .schedule_lines import TYPE_ASSEMBLY


def line_key(material, day, kind):
    return "%s|%s|%s" % (material, day, kind)


def ordered(rows):
    return sorted(rows, key=lambda r: (r["material"], r["date"], 0 if r["type"] == TYPE_ASSEMBLY else 1))


def leftovers(rows):
    left = defaultdict(int)
    last = {}
    for r in ordered(rows):
        if r["excess"]:
            last[r["material"]] = line_key(r["material"], r["date"], r["type"])
        left[r["material"]] += r["excess"] - r["covered"]
    return {last[m]: amount for m, amount in left.items() if amount > 0 and m in last}


def boxable(rows, boxed):
    extra = leftovers(rows)
    lines = []
    for r in ordered(rows):
        key = line_key(r["material"], r["date"], r["type"])
        own = min(r["produced"], r["to_produce"])
        total = own + r["covered"] + extra.get(key, 0)
        if total <= 0:
            continue
        done = boxed.get(key, 0)
        lines.append({"key": key, "material": r["material"], "description": r["description"], "date": r["date"],
                      "type": r["type"], "produced": r["produced"], "covered": r["covered"],
                      "extra": extra.get(key, 0), "total": total, "boxed": done, "available": max(0, total - done)})
    return lines


def by_material(lines):
    groups = {}
    for line in lines:
        group = groups.setdefault(line["material"], {"material": line["material"], "description": line["description"],
                                                     "lines": [], "available": 0, "boxed": 0})
        group["lines"].append(line)
        group["available"] += line["available"]
        group["boxed"] += line["boxed"]
    return list(groups.values())

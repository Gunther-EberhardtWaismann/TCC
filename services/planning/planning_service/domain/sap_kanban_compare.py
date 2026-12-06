import re
from collections import Counter
from types import MappingProxyType

from relowisa_shared.parameters import DEFAULTS

STATUS = MappingProxyType({"1": "Waiting (empty)", "2": "Empty (replenishing)", "3": "In process", "4": "In transit",
                           "5": "Full", "6": "In use", "9": "Incorrect"})
VERDICTS = (("ok", "Same as SAP"), ("increase", "Add kanbans in SAP"), ("decrease", "Remove kanbans in SAP"),
            ("quantity", "Change the pieces per kanban"), ("missing_sap", "Not in SAP"),
            ("missing_calc", "Not calculated"))
VERDICT_TONE = MappingProxyType({"ok": "positive", "increase": "warning", "decrease": "warning", "quantity": "info",
                                 "missing_sap": "negative", "missing_calc": "neutral"})
VERDICT_ORDER = MappingProxyType({v: i for i, (v, _) in enumerate(VERDICTS)})
EXPORT_HEAD = ("Material", "Description", "Family", "Loop", "Calculated kanbans", "SAP kanbans",
               "Difference (kanbans)", "Calculated pieces per kanban", "SAP pieces per kanban", "Calculated pieces",
               "SAP pieces", "Difference (pieces)", "Control cycles (PKNUM)", "Supply area (PRVBE)",
               "Containers (PKPS)", "Result", "BoM down (materials with routing)")


def sap_entries(cycles, containers):
    sap = {}
    for c in cycles:
        entry = sap.setdefault(c["matnr"], {"cycles": [], "cards": 0.0, "pieces": 0.0, "qtys": set(), "areas": set(),
                                            "responsible": set(), "status": Counter()})
        entry["cycles"].append(c["pknum"])
        entry["cards"] += c["behaz"] or 0
        entry["pieces"] += (c["behaz"] or 0) * (c["behmg"] or 0)
        if c["behmg"]:
            entry["qtys"].add(c["behmg"])
        if c["prvbe"]:
            entry["areas"].add(c["prvbe"])
        if c["rgver"]:
            entry["responsible"].add(c["rgver"])
        entry["status"].update(containers.get(c["pknum"], {}))
    for entry in sap.values():
        entry["qty"] = max(entry["qtys"]) if entry["qtys"] else 0.0
        entry["containers"] = sum(entry["status"].values())
    return sap


def status_text(status):
    return sorted(status.items(), key=lambda kv: kv[0])


def verdict_of(calc_cards, calc_qty, sap_cards, sap_qty, in_sap, calculated):
    if not calculated:
        return "missing_calc"
    if not in_sap:
        return "missing_sap"
    if calc_cards > sap_cards:
        return "increase"
    if calc_cards < sap_cards:
        return "decrease"
    if abs((calc_qty or 0) - (sap_qty or 0)) > 0.5:
        return "quantity"
    return "ok"


def row_of(code, description, loop, klass, calc, s, calculated):
    cards, qty = calc
    sap_cards = int(round(s["cards"])) if s else 0
    sap_qty = float(s["qty"]) if s else 0.0
    both = calculated and bool(s)
    return {
        "material": code, "description": description or "", "loop": loop, "class": klass or "", "family": None,
        "calc_cards": cards if calculated else None, "calc_qty": qty if calculated else None,
        "calc_pieces": cards * qty if calculated else None, "in_sap": bool(s),
        "sap_cards": sap_cards if s else None, "sap_qty": sap_qty if s else None,
        "sap_pieces": (s["pieces"] if s else None), "pknums": s["cycles"] if s else [],
        "areas": sorted(s["areas"]) if s else [], "responsible": sorted(s["responsible"]) if s else [],
        "containers": s["containers"] if s else 0, "status": status_text(s["status"]) if s else [],
        "d_cards": (cards - sap_cards) if both else None, "d_qty": (qty - sap_qty) if both else None,
        "d_pieces": (cards * qty - s["pieces"]) if both else None,
        "verdict": verdict_of(cards, qty, sap_cards, sap_qty, bool(s), calculated),
    }


def compare(results, sap, material_info=None):
    material_info = material_info or {}
    rows, seen = [], set()
    for r in results:
        code = r.get("material")
        if not code or code in seen:
            continue
        seen.add(code)
        cards, qty = int(r.get("kanbans") or 0), float(r.get("npk") or 0)
        s = sap.get(code)
        if not s and cards <= 0:
            continue
        rows.append(row_of(code, r.get("description"), r.get("loop_num"), r.get("classification"), (cards, qty), s,
                           True))
    for code, s in sap.items():
        if code in seen or (not s["cards"] and not s["pieces"]):
            continue
        description, family = material_info.get(code, ("", None))
        row = row_of(code, description, None, "", (0, 0.0), s, False)
        row["family"] = family
        rows.append(row)
    return rows


def with_families(rows, info):
    for r in rows:
        r["family"] = info.get(r["material"], ("", None))[1] or ""
        if not r["description"]:
            r["description"] = info.get(r["material"], ("", None))[0]
    return rows


def summarize(rows):
    return {"materials": len(rows), "count": Counter(r["verdict"] for r in rows),
            "calc_cards": sum(r["calc_cards"] or 0 for r in rows), "sap_cards": sum(r["sap_cards"] or 0 for r in rows),
            "calc_pieces": sum(r["calc_pieces"] or 0 for r in rows),
            "sap_pieces": sum(r["sap_pieces"] or 0 for r in rows)}


def matches(r, chosen, text):
    verdict, family, loop, area = chosen
    if verdict and r["verdict"] != verdict:
        return False
    if family and (r["family"] or "") != family:
        return False
    if loop and r["loop"] != loop:
        return False
    if area and area not in r["areas"]:
        return False
    return not text or text in r["material"].upper() or text in (r["description"] or "").upper() \
        or any(text in p for p in r["pknums"])


def filter_rows(rows, verdict="", family="", loop=0, query="", area=""):
    text = re.sub(r"\s+", " ", (query or "").strip().upper())
    out = [r for r in rows if matches(r, (verdict, family, loop, area), text)]
    out.sort(key=lambda r: (VERDICT_ORDER[r["verdict"]] == 0, VERDICT_ORDER[r["verdict"]], -abs(r["d_pieces"] or 0),
                            r["material"]))
    return out


def walk_down(roots, children, routed, descriptions, limits=(DEFAULTS["sap.down_items"], DEFAULTS["sap.down_depth"])):
    max_items, max_depth = limits
    out = {}
    for root in roots:
        items, seen = [], {root}
        stack = [(rel, 0, (root,)) for rel in reversed(sorted(children.get(root, []), key=lambda r: r["component"]))]
        while stack:
            rel, level, path = stack.pop()
            code = rel["component"]
            if code in path or len(path) > max_depth:
                continue
            below = level
            if code in routed and code not in seen:
                seen.add(code)
                items.append({"material": code, "description": descriptions.get(code, ""), "level": level,
                              "quantity": rel.get("quantity"), "unit": rel.get("unit") or ""})
                below = level + 1
            for child in reversed(sorted(children.get(code, []), key=lambda r: r["component"])):
                stack.append((child, below, path + (code,)))
        if items:
            out[root] = {"items": items[:max_items], "more": max(0, len(items) - max_items)}
    return out


def bom_text(down):
    if not down:
        return ""
    lines = ["  " * i["level"] + i["material"] + (" " + i["description"] if i["description"] else "")
             for i in down["items"]]
    if down["more"]:
        lines.append(f"+{down['more']}")
    return "\n".join(lines)


def export_line(r, bom, names):
    return [r["material"], r["description"], r["family"], r["loop"], r["calc_cards"], r["sap_cards"], r["d_cards"],
            r["calc_qty"], r["sap_qty"], r["calc_pieces"], r["sap_pieces"], r["d_pieces"], ", ".join(r["pknums"]),
            ", ".join(r["areas"]), r["containers"], names[r["verdict"]], bom_text(bom.get(r["material"]))]


def load_note(done, skipped, areas=None):
    note = f"{done} loaded" + (f", {skipped} of other families left out" if skipped else "")
    if areas is not None:
        note += f", AAP of {areas} materials"
    return note

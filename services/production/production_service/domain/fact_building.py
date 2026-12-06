from .indicator_measures import ASSEMBLY_WORDS, area_of, as_float, order_key, shift_number
from .oee_sheet import row_has_data
from .process_links import apply_links

REASON_COLUMNS = ("r_programmed", "r_setup", "r_technical", "r_tool", "r_organizational")


def area_maps(area_rows, links, machine_codes):
    by_machine, by_name = {}, {}
    for _area_id, name, pdcl, machine_id in area_rows:
        if machine_id:
            by_machine[machine_id] = (name, pdcl or "")
        by_name.setdefault(name, []).append(machine_id)
    if links:
        for machine_id, code in machine_codes.items():
            hit = links.get(str(code or "").strip())
            if not hit:
                continue
            before = by_machine.get(machine_id)
            if before and machine_id in by_name.get(before[0], []):
                by_name[before[0]].remove(machine_id)
            by_machine[machine_id] = hit
            by_name.setdefault(hit[0], []).append(machine_id)
    return by_machine, by_name


def sheet_facts(sheet, rows, area, pdcl):
    process = sheet["process"] or area
    facts = []
    for row in rows:
        if not row_has_data(row):
            continue
        items = [(i["material"], as_float(i["good"]), as_float(i["scrap"])) for i in row["items"] if i["material"]]
        facts.append({
            "day": sheet["work_date"], "mae": str(sheet["code"]), "process": process, "pdcl": pdcl,
            "shift": row["shift"], "slot": row["label"], "good": row["good"], "nc": row["scrap"],
            "target": row["target"], "wtc": row.get("wtc"), "stop": as_float(row["stop_min"]),
            "setup": as_float(row["setup_min"]),
            "tech": as_float(row["tech_min"]), "org": as_float(row["org_min"]), "items": items,
            "reasons": [row[c] for c in REASON_COLUMNS if row[c]], "src": "sheet"})
    return facts


def history_facts(rows, covered):
    groups = {}
    for (mae, day, shift, slot, pn, good, nc, target, stop, setup, tech, org, *reasons, pdcl, process) in rows:
        if (mae, day) in covered:
            continue
        group_key = (mae, day, slot)
        g = groups.get(group_key)
        if g is None:
            g = groups[group_key] = {
                "day": day, "mae": mae, "process": process or "", "pdcl": pdcl or "",
                "shift": shift_number(shift), "slot": slot or "", "good": 0.0, "nc": 0.0, "target": None,
                "stop": 0.0, "setup": 0.0, "tech": 0.0, "org": 0.0, "items": [], "reasons": [], "src": "history"}
        good, nc = as_float(good), as_float(nc)
        g["good"] += good
        g["nc"] += nc
        if target is not None:
            g["target"] = max(g["target"] or 0.0, target)
        for field, value in (("stop", stop), ("setup", setup), ("tech", tech), ("org", org)):
            g[field] = max(g[field], as_float(value))
        if pn:
            g["items"].append((pn, good, nc))
        for reason in reasons:
            if reason and reason not in g["reasons"]:
                g["reasons"].append(reason)
    return list(groups.values())


def finish(facts, links, words=ASSEMBLY_WORDS):
    apply_links(facts, links)
    for f in facts:
        f["key"] = order_key(f["shift"], f["slot"])
        f["area"] = area_of(f["process"], words)
    return facts


def day_total_rows(history_rows, sheet_totals, links, words=ASSEMBLY_WORDS):
    covered = {(s["mae"], s["day"]) for s in sheet_totals}
    out = [{"day": d, "mae": mae, "process": process, "pdcl": pdcl, "good": good, "nc": nc}
           for d, mae, process, pdcl, good, nc in history_rows if (mae, d) not in covered]
    out.extend(sheet_totals)
    apply_links(out, links)
    for f in out:
        f["area"] = area_of(f["process"], words)
    return out

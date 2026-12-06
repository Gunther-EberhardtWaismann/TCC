from collections import Counter, defaultdict

from .goal_names import key as goal_key

SOURCES = (("chosen", "Chosen here"), ("area", "By the area"), ("file", "From the loaded file"), ("none", "No process"))


def history_maps(rows):
    machines, processes = defaultdict(Counter), defaultdict(Counter)
    for mae, process, pdcl, n in rows:
        mae, process, pdcl = str(mae or "").strip(), (process or "").strip(), (pdcl or "").strip()
        if mae:
            machines[mae][(process, pdcl)] += n
        if process:
            processes[process][pdcl] += n
    per_machine = {}
    for mae, counts in machines.items():
        named = Counter({k: n for k, n in counts.items() if k[0]})
        per_machine[mae] = (named or counts).most_common(1)[0][0]
    per_process = {p: max(c.items(), key=lambda kv: (bool(kv[0]), kv[1]))[0] for p, c in processes.items()}
    return per_machine, per_process


def process_list(area_rows, per_process, goal_names, links):
    pdcl_of, names = {}, set()
    for name, pdcl in area_rows:
        if name and name.strip():
            names.add(name.strip())
            if pdcl and pdcl.strip():
                pdcl_of.setdefault(name.strip(), pdcl.strip())
    for name, pdcl in per_process.items():
        names.add(name)
        if pdcl:
            pdcl_of.setdefault(name, pdcl)
    seen = {goal_key(n) for n in names}
    for name in goal_names:
        name = (name or "").strip()
        if name and goal_key(name) not in seen:
            names.add(name)
            seen.add(goal_key(name))
    for name, pdcl in links.values():
        names.add(name)
        if pdcl:
            pdcl_of.setdefault(name, pdcl)
    rows = [(name, pdcl_of.get(name, "")) for name in names]
    return sorted(rows, key=lambda r: (r[1] == "", r[1].casefold(), r[0].casefold()))


def pdcl_list(known, area_pdcls):
    found = {p for _name, p in known if p}
    found.update(p.strip() for p in area_pdcls if p and p.strip())
    return sorted(found, key=str.casefold)


def machine_rows(registered, from_file, chosen):
    out = []
    for mae in sorted(set(registered) | set(from_file) | set(chosen), key=lambda m: (len(m), m)):
        description, area, area_pdcl = registered.get(mae, ("", "", ""))
        file_process, file_pdcl = from_file.get(mae, ("", ""))
        if mae in chosen:
            (process, pdcl), source = chosen[mae], "chosen"
        elif area:
            process, pdcl, source = area, area_pdcl, "area"
        elif file_process:
            process, pdcl, source = file_process, file_pdcl, "file"
        else:
            process, pdcl, source = "", "", "none"
        out.append({"mae": mae, "registered": mae in registered, "description": description, "area": area,
                    "area_pdcl": area_pdcl, "process": process, "pdcl": pdcl, "source": source,
                    "chosen": chosen.get(mae), "in_history": mae in from_file})
    return out


def wanted_links(values, known, lines, listed):
    wanted = {}
    for mae, (process, pdcl) in values.items():
        mae, process, pdcl = (mae or "").strip(), (process or "").strip(), (pdcl or "").strip()
        if mae not in listed:
            continue
        if not process:
            wanted[mae] = None
            continue
        if process not in known:
            raise ValueError(f"Unknown process: {process}.")
        if pdcl and pdcl not in lines:
            raise ValueError(f"Unknown product line: {pdcl}.")
        wanted[mae] = (process, pdcl or known[process])
    return wanted


def apply_links(facts, links):
    if links:
        for f in facts:
            hit = links.get(f["mae"])
            if hit:
                f["process"], f["pdcl"] = hit
    return facts


def grouped_by_line(known):
    groups = {}
    for name, line in known:
        groups.setdefault(line, []).append(name)
    return list(groups.items())

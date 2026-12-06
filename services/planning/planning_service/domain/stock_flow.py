from types import MappingProxyType

from .sequencing_rules import DEFAULT_STAGES, matches_process, normalize_text

FAMILIES = MappingProxyType({
    "cilindros": ("Cylinders", "CILINDR"),
    "discos": ("Discs", "DISCO"),
    "placas": ("Plates", "PLACA"),
    "carcacas": ("Housings", "CARCA"),
})
MAX_LEVELS = 3


def family_of(loop_description):
    text = normalize_text(loop_description or "")
    for key, (_label, expression) in FAMILIES.items():
        if expression in text:
            return key
    return None


def levels_by_family(deepest=MAX_LEVELS):
    return {key: deepest for key in FAMILIES}


def levels_of_loops(loops, deepest=MAX_LEVELS):
    per_family = levels_by_family(deepest)
    return {number: per_family.get(family_of(description), deepest) for number, description in loops}


def wip_description(description, stages=DEFAULT_STAGES):
    return matches_process(description, ["pre_machined"], stages) or matches_process(description, ["treated"], stages)


def bounded(levels, deepest=MAX_LEVELS):
    return {m: max(1, min(deepest, int(n or 1))) for m, n in levels.items() if m}


def descend(levels, describe, children_of, deepest=MAX_LEVELS, stages=DEFAULT_STAGES):
    paths = {root: [] for root in levels}
    frontier = {root: [(root, 1.0)] for root in levels}
    seen = {root: {root} for root in levels}
    desc = describe(set(levels))
    for depth in range(1, deepest):
        current = {root: [(m, f) for m, f in nodes if levels[root] > depth] for root, nodes in frontier.items()}
        wanted = {m for nodes in current.values() for m, _f in nodes}
        if not wanted:
            break
        down = children_of(wanted)
        desc.update(describe({c for found in down.values() for c, _q in found} - set(desc)))
        frontier = {root: [] for root in levels}
        for root, nodes in current.items():
            step(nodes, depth, (desc, down, seen[root]), (paths[root], frontier[root]), stages)
    return paths, desc


def step(nodes, depth, known, out, stages=DEFAULT_STAGES):
    desc, down, seen = known
    path, frontier = out
    for material, factor in nodes:
        for component, qty in down.get(material, []):
            if component in seen or not wip_description(desc.get(component), stages):
                continue
            seen.add(component)
            share = factor / qty
            path.append((component, depth + 1, share))
            frontier.append((component, share))


def child_index(relations):
    result = {}
    for r in relations:
        qty = float(r["quantity"] or 0)
        result.setdefault(r["parent_material"], []).append((r["component"], qty if qty > 0 else 1.0))
    return result


def claimants(paths):
    result = {}
    for chain in paths.values():
        for material, _level, _factor in chain:
            result[material] = result.get(material, 0) + 1
    return result


def positions(levels, paths, stock, desc):
    result = {}
    shared = claimants(paths)
    for root in levels:
        own = stock.get(root, 0.0)
        chain = []
        for m, level, factor in paths[root]:
            part = stock.get(m, 0.0) / shared.get(m, 1)
            chain.append({"material": m, "description": " ".join((desc.get(m) or "").split()), "level": level,
                          "stock": stock.get(m, 0.0), "shared": shared.get(m, 1), "pieces": part * factor})
        wip = sum(item["pieces"] for item in chain)
        result[root] = {"own": own, "wip": wip, "total": own + wip, "chain": chain}
    return result

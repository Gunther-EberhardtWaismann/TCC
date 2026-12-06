import re

DEPENDENT = re.compile(r"^([A-Za-z0-9]+)\s*/")


def dependent_links(rows):
    links = {}
    for material, data in rows:
        found = DEPENDENT.match(data or "")
        if found and not found.group(1).isdigit() and found.group(1) != material:
            links.setdefault(found.group(1), set()).add(material)
    return {parent: frozenset(found) for parent, found in links.items()}


def md04_materials(links):
    found = set()
    for parent, components in links.items():
        found.add(parent)
        found |= components
    return frozenset(found)


def with_md04(relations, links, components=None, parents=None):
    known = {(r["parent_material"], r["component"]) for r in relations}
    wanted_parents = None if parents is None else set(parents)
    wanted_components = None if components is None else set(components)
    for parent, found in sorted(links.items()):
        if wanted_parents is not None and parent not in wanted_parents:
            continue
        for component in sorted(found):
            if (wanted_components is None or component in wanted_components) and (parent, component) not in known:
                relations.append({"parent_material": parent, "component": component, "alt": None, "quantity": None,
                                  "unit": "", "lines": 0, "operation_no": None, "work_center": None,
                                  "source": "md04"})
    return relations

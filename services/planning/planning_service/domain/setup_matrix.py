from .nominal_sizes import DEFAULT_RULES
from .npk import ALL_SUBCATEGORIES


def chosen_pairs(values, sizes=DEFAULT_RULES.sizes):
    wanted = set()
    for value in values:
        machine_id, _, size = value.partition(":")
        if machine_id.isdigit() and size.isdigit() and int(size) in sizes:
            wanted.add((int(machine_id), int(size)))
    return wanted


def chosen_tags(values):
    wanted = set()
    for value in values:
        machine_id, _, sub = value.partition(":")
        if machine_id.isdigit() and sub in ALL_SUBCATEGORIES:
            wanted.add((int(machine_id), sub))
    return wanted


def typed_times(sizes, typed, symmetric, fill):
    values = {}
    for a in sizes:
        for b in sizes:
            if a != b and typed.get((a, b), "") != "":
                values[(a, b)] = max(0.0, typed[(a, b)])
    if symmetric:
        for (a, b), minutes in list(values.items()):
            values.setdefault((b, a), minutes)
    if fill is not None:
        for a in sizes:
            for b in sizes:
                if a != b:
                    values.setdefault((a, b), max(0.0, fill))
    return values


def setup_rows(machine_id, values, sizes):
    return [(machine_id, a, b, m) for (a, b), m in sorted(values.items()) if a in sizes and b in sizes and a != b]

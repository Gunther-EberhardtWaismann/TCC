from relowisa_shared import families


def with_machines(rows, fits):
    for row in rows:
        row["family"] = families.normalize(row["family"]) or row["family"]
        row["machines"] = fits.get(row["id"], set())
    return rows


class Tracker:

    def __init__(self, devices, family):
        self.by_size = {}
        for d in devices:
            if d["family"] == family:
                self.by_size.setdefault(int(d["nominal_size"]), []).append(dict(d, used=[]))
        for units in self.by_size.values():
            units.sort(key=lambda d: (not d["machines"], d["code"]))

    def limited(self, size):
        return size is not None and size in self.by_size

    def free(self, machine_id, size):
        return [d for d in self.by_size.get(size, []) if len(d["used"]) < int(d["quantity"])
                and (not d["machines"] or machine_id in d["machines"])]

    def can(self, machine_id, size, sizes_on_machine):
        if not self.limited(size) or size in sizes_on_machine:
            return True
        return bool(self.free(machine_id, size))

    def take(self, machine_id, size):
        found = self.free(machine_id, size) if self.limited(size) else []
        if found:
            found[0]["used"].append(machine_id)

    def total(self, size):
        return sum(int(d["quantity"]) for d in self.by_size.get(size, []))

    def summary(self, codes):
        return [dict(id=d["id"], code=d["code"], size=size, quantity=int(d["quantity"]),
                     machines=[codes.get(m, str(m)) for m in d["used"]])
                for size in sorted(self.by_size) for d in self.by_size[size]]

from ... import families
from ..keys import as_key

MAPS = ("loops", "loops_by_id", "materials", "machines", "machine_materials", "areas", "parameters",
        "loop_controllers", "machine_departments", "controllers", "area_departments", "machine_areas",
        "material_controllers", "loop_numbers")


def int_keys(mapping):
    out = {}
    for key, value in (mapping or {}).items():
        try:
            out[int(key)] = value
        except (TypeError, ValueError):
            continue
    return out


class FamilyScope:

    def __init__(self, load):
        self._load = load
        self._cache = {}
        self._raw = {}

    def raw(self, name):
        if name not in self._raw:
            try:
                self._raw[name] = dict(self._load(name) or {})
            except Exception:
                self._raw[name] = {}
        return self._raw[name]

    def _map(self, name):
        if name not in self._cache:
            self._cache[name] = int_keys(self.raw(name))
        return self._cache[name]

    def map(self, name):
        return self._map(name)

    def loop_family(self, number):
        return families.normalize(self._map("loops").get(as_key(number)))

    def loop_family_by_id(self, loop_id):
        return families.normalize(self._map("loops_by_id").get(as_key(loop_id)))

    def material_family(self, material_id):
        return families.normalize(self._map("materials").get(as_key(material_id)))

    def machine_family(self, machine_id):
        machines = self._map("machines")
        key = as_key(machine_id)
        if key not in machines:
            return None
        family = self.loop_family(machines[key])
        if family:
            return family
        return families.normalize(self._map("machine_materials").get(key))

    def area_family(self, area_id):
        return families.normalize(self._map("areas").get(as_key(area_id)))

    def parameter_machine(self, parameter_id):
        return as_key(self._map("parameters").get(as_key(parameter_id)))


class CombinedLoader:

    def __init__(self, *sources):
        self.sources = sources

    def __call__(self, name):
        for names, load in self.sources:
            if name in names:
                return load(name)
        return {}

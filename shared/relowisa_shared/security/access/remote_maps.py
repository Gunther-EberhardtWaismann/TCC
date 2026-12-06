from ...caching import TtlCache
from ..policy_source import seconds_from

MAPS_TTL = 10

PLANNING_MAPS = frozenset({"loops", "loops_by_id", "materials", "machines", "machine_materials", "parameters",
                           "loop_controllers", "machine_departments", "controllers", "material_controllers",
                           "loop_numbers"})
PRODUCTION_MAPS = frozenset({"areas", "area_departments", "machine_areas"})


class RemoteFamilyMaps:

    def __init__(self, planning=None, production=None, ttl=None):
        self.planning = planning
        self.production = production
        self.cache = TtlCache(seconds_from("RELOWISA_MAPS_TTL", MAPS_TTL) if ttl is None else ttl, size=32)

    def client_for(self, name):
        if name in PLANNING_MAPS:
            return self.planning
        if name in PRODUCTION_MAPS:
            return self.production
        return None

    def __call__(self, name):
        client = self.client_for(name)
        if client is None:
            return {}
        return self.cache.get(name, lambda: client.get_json("/internal/families/" + name) or {})


class RemoteMachineCodes:

    def __init__(self, planning, ttl=None):
        self.planning = planning
        self.cache = TtlCache(seconds_from("RELOWISA_MAPS_TTL", MAPS_TTL) if ttl is None else ttl, size=2)

    def __call__(self):
        data = self.cache.get("codes", lambda: self.planning.get_json("/internal/machine-codes") or {})
        out = {}
        for key, code in data.items():
            try:
                out[int(key)] = str(code or "").upper()
            except (TypeError, ValueError):
                continue
        return out

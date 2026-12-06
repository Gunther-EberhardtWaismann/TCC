from types import MappingProxyType

from relowisa_shared.http import ServiceClient

CALLER = "identity"
LINK_SERVICES = MappingProxyType({"materials": "planning", "machines": "planning", "loops": "planning",
                                  "areas": "production"})


class ServiceDirectory:

    def __init__(self, registry):
        self.planning = ServiceClient("planning", CALLER, registry)
        self.production = ServiceClient("production", CALLER, registry)
        self.activity = ServiceClient("activity", CALLER, registry)

    def master_data(self):
        return (self.planning, self.production)

    def link_client(self, kind):
        return self.planning if LINK_SERVICES[kind] == "planning" else self.production

    def recent_changes(self, limit=12):
        try:
            return self.activity.get_json("/internal/audit/recent", params={"limit": limit}) or []
        except Exception:
            return []

    def plant_usage(self, default_plant):
        effective, explicit = {}, {}
        for client in self.master_data():
            try:
                found = client.get_json("/internal/plant-usage", params={"default_plant": default_plant or 0}) or {}
            except Exception:
                found = {}
            for target, key in ((effective, "effective"), (explicit, "explicit")):
                for table, per_plant in (found.get(key) or {}).items():
                    target[table] = {int(k): v for k, v in per_plant.items()}
        return effective, explicit

    def filter_options(self):
        merged = {}
        for client in self.master_data():
            try:
                found = client.get_json("/internal/filter-options") or {}
            except Exception:
                found = {}
            for field, values in found.items():
                merged.setdefault(field, [])
                merged[field] = sorted(set(merged[field]) | set(values)) if merged[field] else list(values)
        return merged

    def link_rows(self, kind, filters, default_plant, limit):
        params = dict(filters, kind=kind, default_plant=default_plant or 0, limit=limit)
        try:
            return self.link_client(kind).get_json("/internal/plant-links", params=params) or {"rows": [], "total": 0}
        except Exception:
            return {"rows": [], "total": 0}

    def assign_links(self, kind, payload):
        return self.link_client(kind).post_json("/internal/plant-links", dict(payload, kind=kind)) or {}

    def org_planning(self):
        try:
            return self.planning.get_json("/internal/org/planning") or {}
        except Exception:
            return {}

    def org_areas(self):
        try:
            return self.production.get_json("/internal/org/areas") or []
        except Exception:
            return []

    def controllers_in_use(self):
        found = self.org_planning().get("controllers") or {}
        return {str(code).strip().upper(): dict(counts or {}) for code, counts in found.items() if str(code).strip()}

    def family_usage(self, code):
        code = str(code or "").upper()
        found = dict((self.org_planning().get("usage") or {}).get(code) or {})
        found["areas"] = sum(1 for a in self.org_areas() if str(a.get("family") or "").upper() == code)
        return found

    def forget_group(self, group_id):
        try:
            self.planning.post_json("/internal/groups/forget", {"group_id": group_id})
        except Exception:
            return False
        return True

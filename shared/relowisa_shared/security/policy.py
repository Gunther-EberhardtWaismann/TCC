from types import MappingProxyType
from urllib.parse import urlencode

from ..platform import ADMIN_GROUP, GROUP_FAMILY_MAP, OPERATOR_GROUP
from .filters import DEPARTMENT_FILL, FILL_EMPTY, ID_PARAMS, PARAM_FIELD
from .imports_catalog import FAMILY_IMPORTS
from .screens import screen_of

LEVELS = ("none", "view", "edit")
LEVEL_RANK = MappingProxyType({"none": 0, "view": 1, "edit": 2})
PLANT_COOKIE = "relowisa-plant"


def as_int(value):
    try:
        return int(str(value).strip())
    except ValueError:
        return 0


def subjects(principal):
    return ["g:%d" % gid for gid in sorted(principal.group_ids)]


def id_set(text):
    return frozenset(int(x) for x in str(text or "").split(",") if x.strip().isdigit())


class Policy:

    def __init__(self, data=None):
        data = data or {}
        self.version = data.get("version", 0)
        self.groups = {int(k): self._group(g) for k, g in (data.get("groups") or {}).items()}
        self.by_name = {g["name"].upper(): g for g in self.groups.values() if g["active"]}
        self.by_entra = {g["entra_id"].strip().lower(): g for g in self.groups.values()
                         if g["active"] and g.get("entra_id")}
        self.plants = {int(k): dict(p) for k, p in (data.get("plants") or {}).items()}
        self.plant_links = {s: set(ids) for s, ids in (data.get("plant_links") or {}).items()}
        self.screens = {s: dict(levels) for s, levels in (data.get("screens") or {}).items()}
        self.filters = {}
        for rule in data.get("filters") or ():
            allowed = rule.get("allowed")
            allowed = frozenset(str(v).upper() for v in allowed) if allowed else None
            self.filters.setdefault(rule["subject"], {})[(rule["field"], rule.get("screen") or "")] = (
                allowed, bool(rule.get("visible", True)))
        self.imports = {k: frozenset(int(x) for x in ids) for k, ids in (data.get("imports") or {}).items()}
        self.settings = dict(data.get("settings") or {})
        self.departments = {int(k): self._department(d) for k, d in (data.get("departments") or {}).items()}
        self.families = {str(k).upper(): self._family(f) for k, f in (data.get("families") or {}).items()}
        self.controllers = {str(k).strip().upper(): as_int(v) for k, v in (data.get("controllers") or {}).items()
                            if str(k).strip()}

    @staticmethod
    def _group(g):
        g = dict(g)
        g["family_set"] = frozenset(f.strip().upper() for f in (g.get("families") or "").split(",") if f.strip())
        g["active"] = bool(g.get("active", 1))
        g["all_departments"] = str(g.get("departments") or "").strip() == "*"
        g["department_set"] = id_set(g.get("departments"))
        g["all_families"] = bool(g.get("all_families"))
        return g

    @staticmethod
    def _department(d):
        d = dict(d)
        d["id"] = as_int(d.get("id"))
        d["plant_id"] = as_int(d.get("plant_id"))
        d["active"] = bool(d.get("active", 1))
        d["is_default"] = bool(d.get("is_default"))
        return d

    @staticmethod
    def _family(f):
        f = dict(f)
        f["code"] = str(f.get("code") or "").upper()
        f["department_id"] = as_int(f.get("department_id"))
        f["sort_order"] = as_int(f.get("sort_order"))
        f["active"] = bool(f.get("active", 1))
        return f

    def default_department(self):
        found = [d["id"] for d in self.departments.values() if d["active"] and d["is_default"]]
        return min(found) if found else None

    def department_list(self, active_only=True):
        rows = [d for d in self.departments.values() if d["active"] or not active_only]
        return sorted(rows, key=lambda d: (self.plants.get(d["plant_id"], {}).get("code", ""), d["code"]))

    def department_name(self, department_id):
        d = self.departments.get(as_int(department_id))
        return d["name"] if d else ""

    def family_rows(self, department_ids=None, active_only=True):
        rows = [f for f in self.families.values() if (f["active"] or not active_only)
                and (department_ids is None or f["department_id"] in department_ids)]
        return sorted(rows, key=lambda f: (f["sort_order"], f["name"].casefold(), f["code"]))

    def family_codes(self, department_ids=None, active_only=True):
        return [f["code"] for f in self.family_rows(department_ids, active_only)]

    def family_name(self, code):
        f = self.families.get(str(code or "").upper())
        return f["name"] if f else str(code or "")

    def family_names(self):
        return {code: f["name"] for code, f in self.families.items()}

    def family_order(self, code):
        codes = self.family_codes(active_only=False)
        code = str(code or "").upper()
        return codes.index(code) if code in codes else len(codes)

    def known_family(self, code, active_only=True):
        f = self.families.get(str(code or "").upper())
        return bool(f) and (f["active"] or not active_only)

    def family_department(self, code):
        f = self.families.get(str(code or "").upper())
        return f["department_id"] if f and f["department_id"] in self.departments else None

    def controller_department(self, code):
        for part in str(code or "").replace(";", ",").split(","):
            found = self.controllers.get(part.strip().upper())
            if found in self.departments:
                return found
        return self.default_department()

    def department_of(self, family=None, controller=None, explicit=None):
        if as_int(explicit) in self.departments:
            return as_int(explicit)
        return self.family_department(family) or self.controller_department(controller)

    def group_departments(self, g):
        found = set(g["department_set"])
        found |= {self.family_department(f) for f in g["family_set"]} - {None}
        return frozenset(d for d in found if d in self.departments)

    def default_plant(self):
        wanted = self.settings.get("default_plant")
        if wanted and str(wanted).isdigit() and int(wanted) in self.plants:
            return int(wanted)
        return min(self.plants) if self.plants else None

    def setting(self, name, default=""):
        value = self.settings.get(name)
        return default if value in (None, "") else value

    def setting_int(self, name, default):
        try:
            return max(1, int(self.setting(name, "") or default))
        except ValueError:
            return default

    def group_powers(self, names):
        superadmin, operator, every, fams, ids, depts, managed = False, False, False, set(), set(), set(), set()
        for name in names:
            g = self.by_name.get(str(name).upper())
            if g is None:
                superadmin |= name == ADMIN_GROUP
                operator |= name == OPERATOR_GROUP
                if name in GROUP_FAMILY_MAP:
                    fams.add(GROUP_FAMILY_MAP[name])
                    depts |= {self.family_department(GROUP_FAMILY_MAP[name])} - {None}
                continue
            ids.add(g["id"])
            superadmin |= bool(g["superadmin"])
            operator |= bool(g["operator"])
            every |= g["all_departments"]
            fams |= g["family_set"]
            mine = set(self.departments) if g["all_departments"] else set(self.group_departments(g))
            depts |= mine
            if g["all_families"]:
                managed |= mine
                fams |= set(self.family_codes(mine, active_only=False))
        return {"admin": superadmin, "families": frozenset(fams), "operator": operator, "group_ids": frozenset(ids),
                "departments": frozenset(depts), "all_departments": every, "managed_departments": frozenset(managed)}

    def visible_departments(self, principal):
        if principal.admin or principal.all_departments:
            return None
        return frozenset(d for d in principal.departments if d in self.departments)

    def group_names(self):
        return [g["name"] for g in self.by_name.values()]

    def entra_map(self):
        return {key: g["name"] for key, g in self.by_entra.items()}

    def screen_levels(self, principal, screen):
        if screen is None or principal.admin:
            return {None}
        levels = {self.screens.get(s, {}).get(screen) for s in subjects(principal)}
        return levels or {None}

    def screen_level(self, principal, screen):
        levels = self.screen_levels(principal, screen)
        if levels == {"none"}:
            return "none"
        explicit = [lv for lv in levels if lv and lv != "none"]
        return max(explicit, key=LEVEL_RANK.get) if explicit else None

    def import_groups(self, kind):
        return self.imports.get(kind)

    def default_import_groups(self, kind):
        if kind not in FAMILY_IMPORTS:
            return frozenset()
        return frozenset(g["id"] for g in self.groups.values() if g["active"] and (g["family_set"] or g["all_families"]))

    def can_import(self, principal, kind):
        if principal.admin:
            return True
        groups = self.import_groups(kind)
        if groups is None:
            return bool(principal.families) and kind in FAMILY_IMPORTS
        return bool(set(principal.group_ids) & groups)

    def plant_list(self, active_only=True):
        return [p for p in self.plants.values() if p.get("active", 1) or not active_only]

    def user_plants(self, principal):
        if principal.admin:
            return None
        ids = set()
        for subject in subjects(principal):
            ids |= self.plant_links.get(subject, set())
        return ids or None

    def chosen_plant(self, principal, cookie_value):
        if cookie_value == "all":
            return None
        wanted = as_int(cookie_value or 0)
        allowed = self.user_plants(principal)
        if wanted and wanted in self.plants and (allowed is None or wanted in allowed):
            return wanted
        return None

    def plant_scope(self, principal, cookie_value=None):
        chosen = self.chosen_plant(principal, cookie_value)
        if chosen:
            return {chosen}
        return self.user_plants(principal)

    def new_row_plant(self, principal, cookie_value=None):
        chosen = self.chosen_plant(principal, cookie_value)
        if chosen:
            return chosen
        allowed = self.user_plants(principal)
        if allowed and len(allowed) == 1:
            return next(iter(allowed))
        return self.default_plant()

    def plant_zone(self, plant_id, fallback):
        plant = self.plants.get(plant_id or self.default_plant()) or {}
        return plant.get("timezone") or fallback

    def field_rule(self, principal, field, screen, limits=None):
        allowed, visible = self.explicit_rule(principal, field, screen)
        limit = limits.get(field) if limits is not None else None
        if limit is None:
            return allowed, visible
        return (limit if allowed is None else allowed & limit), visible

    def explicit_rule(self, principal, field, screen):
        if principal.admin:
            return None, True
        found = []
        for subject in subjects(principal):
            rules = self.filters.get(subject, {})
            for key in ((field, screen or ""), (field, "")):
                if key in rules:
                    found.append(rules[key])
                    break
        if not found:
            return None, True
        visible = any(v for _, v in found)
        if any(a is None for a, _ in found):
            return None, visible
        union = set()
        for a, _ in found:
            union |= a
        return frozenset(union), visible

    def narrow_query(self, principal, path, query_items, machine_codes, limits=None):
        if principal.admin:
            return None
        screen = screen_of(path)
        if screen is None:
            return None
        present = {}
        for name, value in query_items:
            present.setdefault(name, []).append(value)
        fill = set(FILL_EMPTY.get(screen, ()))
        changes, ids = {}, None
        for param, field in PARAM_FIELD.items():
            explicit, _ = self.explicit_rule(principal, field, screen)
            filling = param in fill and (explicit is not None or param in DEPARTMENT_FILL)
            if param not in present and not filling:
                continue
            allowed, _ = self.field_rule(principal, field, screen, limits)
            if allowed is None:
                continue
            wanted = [v for v in present.get(param, []) if str(v).strip()]
            if param in ID_PARAMS:
                ids = ids if ids is not None else machine_codes()
                keep = [v for v in wanted if ids.get(as_int(v), "") in allowed]
                if not keep:
                    if not wanted:
                        continue
                    allowed_ids = sorted(mid for mid, code in ids.items() if code in allowed)
                    keep = [str(allowed_ids[0])] if allowed_ids else ["0"]
            else:
                keep = [v for v in wanted if str(v).strip().upper() in allowed]
                if not keep:
                    keep = sorted(allowed) or ["-"]
            if keep != present.get(param, []):
                changes[param] = keep
        if not changes:
            return None
        items = [(n, v) for n, v in query_items if n not in changes]
        for param, values in changes.items():
            items += [(param, v) for v in values]
        return urlencode(items)

    def hidden_params(self, principal, path):
        if principal.admin:
            return []
        screen = screen_of(path)
        if screen is None:
            return []
        return [param for param, field in PARAM_FIELD.items() if not self.field_rule(principal, field, screen)[1]]

    def allowed_options(self, principal, field, path, options, limits=None):
        allowed, _ = self.field_rule(principal, field, screen_of(path), limits)
        if allowed is None:
            return options
        out = []
        for item in options:
            value = item[0] if isinstance(item, (tuple, list)) else item
            if str(value).upper() in allowed:
                out.append(item)
        return out

    def scope_sql(self, principal, path, columns, cookie_value=None, limits=None):
        if principal.admin and not cookie_value:
            return "", []
        parts, args = [], []
        if "plant" in columns:
            ids = self.plant_scope(principal, cookie_value)
            if ids is not None:
                default = self.default_plant() or 0
                marks = ",".join("?" * len(ids))
                parts.append(f"COALESCE({columns['plant']}, {int(default)}) IN ({marks})")
                args += sorted(ids)
        screen = screen_of(path)
        for field, expr in columns.items():
            if field == "plant":
                continue
            allowed, _ = self.field_rule(principal, field, screen, limits)
            if allowed is None:
                continue
            values = sorted(allowed)
            if not values:
                parts.append("0")
                continue
            parts.append(f"UPPER(CAST({expr} AS TEXT)) IN ({','.join('?' * len(values))})")
            args += values
        return "".join(" AND " + p for p in parts), args


EMPTY_POLICY = Policy()

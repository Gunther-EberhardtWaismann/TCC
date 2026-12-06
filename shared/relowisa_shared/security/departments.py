from .keys import as_key

LIMITED_FIELDS = ("family", "mrp_controller", "loop", "machine")
NEVER = "\x00"


def upper_set(values):
    return frozenset(str(v).strip().upper() for v in values if str(v or "").strip())


def marks(values):
    return ",".join("?" * len(values))


def text_of(expr):
    return f"UPPER(COALESCE(CAST({expr} AS TEXT), ''))"


class PartialView:

    def __init__(self, view, skipped):
        self.view = view
        self.skipped = frozenset(skipped)

    def get(self, field):
        return None if field in self.skipped else self.view.get(field)


class DepartmentView:

    def __init__(self, policy, user, scope=None, machine_codes=None):
        self.policy = policy
        self.user = user
        self.scope = scope
        self.machine_codes_loader = machine_codes or (lambda: {})
        self.ids = policy.visible_departments(user)
        self.cache = {}

    @property
    def limited(self):
        return self.ids is not None

    def sees(self, department_id):
        return not self.limited or department_id in self.ids

    def can_edit(self, family, department):
        user = self.user
        return user.admin or (bool(family) and user.can_family(family)) or user.can_department(department)

    def can_edit_machine(self, machine_id):
        family = self.scope.machine_family(machine_id) if self.scope is not None else None
        return self.can_edit(family, self.machine_department(machine_id))

    def remember(self, key, work):
        if key not in self.cache:
            self.cache[key] = work()
        return self.cache[key]

    def map(self, name):
        if self.scope is None:
            return {}
        return self.scope.map(name)

    def raw(self, name):
        if self.scope is None:
            return {}
        return self.scope.raw(name)

    def families(self):
        if not self.limited:
            return None
        return frozenset(code for code, f in self.policy.families.items() if f["department_id"] in self.ids)

    def controllers(self):
        if not self.limited:
            return None

        def work():
            known = set(self.policy.controllers) | upper_set(self.raw("controllers"))
            return frozenset(c for c in known if self.policy.controller_department(c) in self.ids)
        return self.remember("controllers", work)

    def controller_ok(self, code):
        return not self.limited or self.policy.controller_department(code) in self.ids

    def material_department(self, family, controller):
        return self.policy.department_of(family, controller)

    def material_ok(self, family, controller):
        return not self.limited or self.material_department(family, controller) in self.ids

    def material_department_by_id(self, material_id):
        material_id = as_key(material_id)
        return self.policy.department_of(self.map("materials").get(material_id),
                                         self.map("material_controllers").get(material_id))

    def without(self, fields):
        return PartialView(self, fields) if self.limited else self

    def loop_department(self, number):
        number = as_key(number)
        family = self.map("loops").get(number)
        return self.policy.department_of(family, self.map("loop_controllers").get(number))

    def loop_department_by_id(self, loop_id):
        return self.loop_department(self.map("loop_numbers").get(as_key(loop_id)))

    def area_department(self, area_id):
        area_id = as_key(area_id)
        return self.policy.department_of(self.map("areas").get(area_id), None,
                                         self.map("area_departments").get(area_id))

    def machine_department(self, machine_id):
        machine_id = as_key(machine_id)
        explicit = as_key(self.map("machine_departments").get(machine_id))
        if explicit in self.policy.departments:
            return explicit
        area = as_key(self.map("machine_areas").get(machine_id))
        if area:
            return self.area_department(area)
        loop = as_key(self.map("machines").get(machine_id))
        if loop:
            return self.loop_department(loop)
        return self.policy.default_department()

    def loops(self):
        if not self.limited:
            return None
        return self.remember("loops", lambda: frozenset(
            number for number in self.map("loops") if self.loop_department(number) in self.ids))

    def machine_ids(self):
        if not self.limited:
            return None
        return self.remember("machine_ids", lambda: frozenset(
            machine_id for machine_id in self.map("machines") if self.machine_department(machine_id) in self.ids))

    def area_ids(self):
        if not self.limited:
            return None
        return self.remember("area_ids", lambda: frozenset(
            area_id for area_id in set(self.map("areas")) | set(self.map("area_departments"))
            if self.area_department(area_id) in self.ids))

    def machine_codes(self):
        if not self.limited:
            return None

        def work():
            allowed = self.machine_ids()
            codes = {}
            try:
                codes = self.machine_codes_loader() or {}
            except Exception:
                codes = {}
            return frozenset(str(code).strip().upper() for machine_id, code in codes.items()
                             if as_key(machine_id) in allowed and str(code or "").strip())
        return self.remember("machine_codes", work)

    def get(self, field):
        if not self.limited or field not in LIMITED_FIELDS:
            return None
        if field == "family":
            return self.families()
        if field == "mrp_controller":
            return self.controllers()
        if field == "loop":
            return frozenset(str(n) for n in self.loops())
        return self.machine_codes()

    def in_sql(self, expr, values):
        if values is None:
            return "", []
        values = sorted(values)
        if not values:
            return " AND 0", []
        return f" AND {text_of(expr)} IN ({marks(values)})", values

    def ids_sql(self, expr, values):
        if values is None:
            return "", []
        values = sorted(int(v) for v in values)
        if not values:
            return " AND 0", []
        return f" AND {expr} IN ({marks(values)})", values

    def family_sql(self, expr):
        return self.in_sql(expr, self.families())

    def controller_sql(self, expr):
        return self.in_sql(expr, self.controllers_with_blank())

    def controllers_with_blank(self):
        found = self.controllers()
        if found is None:
            return None
        return found | ({""} if self.policy.default_department() in self.ids else set())

    def material_sql(self, family_expr, controller_expr):
        if not self.limited:
            return "", []
        mine = sorted(self.families()) or [NEVER]
        known = sorted(self.policy.families) or [NEVER]
        controllers = sorted(self.controllers_with_blank()) or [NEVER]
        sql = (f" AND ({text_of(family_expr)} IN ({marks(mine)}) OR ({text_of(family_expr)} NOT IN ({marks(known)})"
               f" AND {text_of(controller_expr)} IN ({marks(controllers)})))")
        return sql, mine + known + controllers

    def machine_sql(self, id_expr):
        return self.ids_sql(id_expr, self.machine_ids())

    def area_sql(self, id_expr):
        return self.ids_sql(id_expr, self.area_ids())

    def loop_sql(self, number_expr):
        return self.ids_sql(number_expr, self.loops())

    def family_rows(self, active_only=True):
        return self.policy.family_rows(self.ids, active_only)

    def family_codes(self, active_only=True):
        return [f["code"] for f in self.family_rows(active_only)]

    def departments(self):
        return [d for d in self.policy.department_list() if self.sees(d["id"])]


def unlimited(policy, user):
    return DepartmentView(policy, user)

from dataclasses import asdict, dataclass, field, replace

from ..platform import GROUP_FAMILY_MAP, OPERATOR_GROUP

SET_FIELDS = ("groups", "entra_groups", "families")
ID_FIELDS = ("group_ids", "departments", "managed_departments")


@dataclass(frozen=True)
class Principal:
    groups: frozenset = field(default_factory=frozenset)
    entra_groups: frozenset = field(default_factory=frozenset)
    authenticated: bool = True
    reason: str = ""
    overage: bool = False
    admin: bool = False
    families: frozenset = field(default_factory=frozenset)
    operator: bool = False
    group_ids: frozenset = field(default_factory=frozenset)
    simulated: bool = False
    departments: frozenset = field(default_factory=frozenset)
    all_departments: bool = False
    managed_departments: frozenset = field(default_factory=frozenset)

    @property
    def manager(self):
        return self.admin or bool(self.families) or bool(self.managed_departments)

    @property
    def any(self):
        return self.authenticated and (self.admin or bool(self.families) or self.operator or bool(self.group_ids))

    def can_family(self, family):
        return self.admin or (bool(family) and family in self.families)

    def can_department(self, department_id):
        return self.admin or (department_id is not None and department_id in self.managed_departments)

    def sees_department(self, department_id):
        return self.admin or self.all_departments or (department_id is not None and department_id in self.departments)

    def role_names(self, policy=None):
        if self.admin:
            return ["Administrator"]
        builtin = {OPERATOR_GROUP, *GROUP_FAMILY_MAP}
        others = sorted(g for g in self.groups if g not in builtin)
        if policy is None:
            shown = [fam.title() for fam in sorted(self.families)]
        else:
            whole = sorted((policy.department_name(d) for d in self.managed_departments
                            if policy.department_name(d)), key=str.casefold)
            single = sorted({policy.family_name(fam) for fam in self.families
                             if policy.family_department(fam) not in self.managed_departments}, key=str.casefold)
            shown = whole + single
        return shown + (["Operators"] if self.operator else []) + others

    def with_changes(self, **changes):
        return replace(self, **changes)

    def to_dict(self):
        data = asdict(self)
        for key in SET_FIELDS + ID_FIELDS:
            data[key] = sorted(data[key])
        return data

    @classmethod
    def from_dict(cls, data):
        data = dict(data or {})
        known = {f for f in cls.__dataclass_fields__}
        data = {k: v for k, v in data.items() if k in known}
        for key in SET_FIELDS:
            data[key] = frozenset(str(v) for v in data.get(key) or ())
        for key in ID_FIELDS:
            data[key] = frozenset(int(v) for v in data.get(key) or ())
        return cls(**data)


ANONYMOUS = Principal(authenticated=False, reason="no_header")


@dataclass(frozen=True)
class Session:
    user: Principal = ANONYMOUS
    real: Principal = ANONYMOUS

    def to_dict(self):
        return {"user": self.user.to_dict(), "real": self.real.to_dict()}

    @classmethod
    def from_dict(cls, data):
        data = data or {}
        user = Principal.from_dict(data.get("user"))
        real = Principal.from_dict(data.get("real")) if data.get("real") else user
        return cls(user=user, real=real)

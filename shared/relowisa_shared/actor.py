from dataclasses import dataclass, field
from types import MappingProxyType

from .i18n import TRANSLATOR
from .i18n import formats as number_formats
from .security.departments import DepartmentView
from .security.policy import EMPTY_POLICY, Policy
from .security.principal import Principal
from .security.screens import screen_of
from .timekeeping import clock, dates

DEPARTMENT_KEYS = MappingProxyType({
    "material": ("family", "mrp_controller", "loop", "machine"),
    "machine_id": ("machine", "loop"),
    "loop_number": ("loop", "family"),
    "area_id": ("family",),
})


@dataclass(frozen=True)
class Actor:
    user: Principal = field(default_factory=Principal)
    policy: Policy = EMPTY_POLICY
    plant_cookie: str = ""
    path: str = "/"
    language: str = "en-GB"
    date_key: str = dates.DEFAULT
    zone_name: str = clock.DEFAULT_ZONE
    limits: object = None

    @property
    def departments(self):
        return self.limits if self.limits is not None else DepartmentView(self.policy, self.user)

    def scope_sql(self, columns, path=None):
        plain = {key: expr for key, expr in columns.items() if key not in DEPARTMENT_KEYS}
        skipped = {name for key in columns if key in DEPARTMENT_KEYS for name in DEPARTMENT_KEYS[key]}
        limits = self.limits.without(skipped) if skipped and self.limits is not None else self.limits
        sql, args = self.policy.scope_sql(self.user, path or self.path, plain, self.plant_cookie, limits)
        args = list(args)
        view = self.departments
        for key, extra in (("material", lambda: view.material_sql(*columns["material"])),
                           ("machine_id", lambda: view.machine_sql(columns["machine_id"])),
                           ("loop_number", lambda: view.loop_sql(columns["loop_number"])),
                           ("area_id", lambda: view.area_sql(columns["area_id"]))):
            if key in columns:
                more_sql, more_args = extra()
                sql, args = sql + more_sql, args + list(more_args)
        return sql, args

    def new_row_plant(self):
        return self.policy.new_row_plant(self.user, self.plant_cookie)

    def plant_scope(self):
        return self.policy.plant_scope(self.user, self.plant_cookie)

    def field_rule(self, field_name, path=None):
        return self.policy.field_rule(self.user, field_name, screen_of(path or self.path), self.limits)

    def allowed_options(self, field_name, options, path=None):
        return self.policy.allowed_options(self.user, field_name, path or self.path, options, self.limits)

    def now(self):
        return clock.now(self.zone_name)

    def today(self):
        return clock.today(self.zone_name)

    def stamp(self, micro=False):
        return clock.stamp(self.zone_name, micro)

    def t(self, text, **values):
        return TRANSLATOR.text(text, self.language, **values)

    def translate(self, text):
        return TRANSLATOR.translate(text, self.language)

    def date_text(self, value):
        return dates.date_text(value, self.date_key)

    def datetime_text(self, value, seconds=False):
        return dates.datetime_text(value, self.date_key, seconds)

    def number(self, value, decimals=0):
        return number_formats.number(self.language, value, decimals)


SYSTEM = Actor(user=Principal(admin=True))

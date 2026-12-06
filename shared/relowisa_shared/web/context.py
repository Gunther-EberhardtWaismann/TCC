from dataclasses import dataclass, field

from bottle import request

from ..actor import Actor
from ..security.access import AccessContext
from ..security.departments import DepartmentView
from ..security.policy import EMPTY_POLICY, Policy
from ..security.principal import Session
from ..timekeeping import clock, dates

CONTEXT_KEY = "relowisa.context"


@dataclass
class RequestContext:
    runtime: object
    session: Session = field(default_factory=Session)
    policy: Policy = EMPTY_POLICY
    language: str = "en-GB"
    plant_cookie: str = ""
    path: str = "/"
    cache: dict = field(default_factory=dict)

    @property
    def user(self):
        return self.session.user

    @property
    def real(self):
        return self.session.real

    @property
    def scope(self):
        if "scope" not in self.cache:
            self.cache["scope"] = self.runtime.scope_for(self)
        return self.cache["scope"]

    @property
    def departments(self):
        if "departments" not in self.cache:
            self.cache["departments"] = DepartmentView(self.policy, self.user, self.scope,
                                                       lambda: self.runtime.machine_codes(self))
        return self.cache["departments"]

    @property
    def date_key(self):
        return dates.valid_key(self.policy.setting("date_format", dates.DEFAULT))

    @property
    def plant(self):
        return self.policy.new_row_plant(self.user, self.plant_cookie)

    @property
    def zone_name(self):
        return self.policy.plant_zone(self.plant, clock.DEFAULT_ZONE)

    def access(self):
        return AccessContext(self.user, self.policy, self.scope, self.departments)

    def actor(self, path=None):
        return Actor(user=self.user, policy=self.policy, plant_cookie=self.plant_cookie, path=path or self.path,
                     language=self.language, date_key=self.date_key, zone_name=self.zone_name,
                     limits=self.departments)


def current():
    try:
        environ = request.environ
    except (AttributeError, RuntimeError):
        return None
    return environ.get(CONTEXT_KEY)


def require():
    ctx = current()
    if ctx is None:
        raise RuntimeError("no request context")
    return ctx


def install(environ, ctx):
    environ[CONTEXT_KEY] = ctx


def actor(path=None):
    ctx = current()
    return ctx.actor(path) if ctx is not None else Actor()


def user():
    return require().user


def real_user():
    return require().real


def policy():
    ctx = current()
    return ctx.policy if ctx is not None else EMPTY_POLICY


def language():
    ctx = current()
    return ctx.language if ctx is not None else "en-GB"

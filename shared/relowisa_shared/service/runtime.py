from ..security.access import ENGINE, Body
from ..security.access.scope import FamilyScope
from ..security.auth_mode import auth_mode
from ..timekeeping import clock


class ServiceRuntime:

    def __init__(self, name, views, policy_source, scope_loader=None, machine_codes=None, engine=ENGINE):
        self.name = name
        self.views = views
        self.policy_source = policy_source
        self.scope_loader = scope_loader or (lambda name: {})
        self.machine_codes_loader = machine_codes or (lambda: {})
        self.engine = engine

    def policy(self):
        policy = self.policy_source.current()
        clock.share_with_database(policy.plant_zone(None, clock.DEFAULT_ZONE))
        return policy

    def scope_for(self, ctx):
        return FamilyScope(self.scope_loader)

    def can(self, ctx, method, path, fields):
        hidden = {k: str(v) for k, v in (fields or {}).items()}
        return self.engine.decide(ctx.access(), method, path, Body(method, hidden=hidden))

    def machine_codes(self, ctx):
        return self.machine_codes_loader()

    @staticmethod
    def auth_mode():
        return auth_mode()

from dataclasses import dataclass

from ..screens import screen_of
from . import checks
from .rules import RULES


@dataclass(frozen=True)
class AccessContext:
    user: object
    policy: object
    scope: object
    departments: object = None


def normal_method(method):
    return "GET" if method == "HEAD" else method


class AccessEngine:

    def __init__(self, rules=RULES):
        self.rules = tuple(rules)

    def decide(self, ctx, method, path, body):
        method = normal_method(method)
        body = body.for_method(method)
        levels = {None}
        if ctx.user.any and not path.startswith(("/admin", "/static/")):
            levels = ctx.policy.screen_levels(ctx.user, screen_of(path))
        return any(self._decide_level(level, ctx, method, path, body) for level in levels)

    def _decide_level(self, level, ctx, method, path, body):
        user = ctx.user
        if level == "none":
            return False
        if level == "view" and method == "GET":
            return True
        if level == "view":
            return False
        for rule in self.rules:
            if method in rule.methods:
                m = rule.pattern.fullmatch(path)
                if m:
                    if rule.check is None:
                        return True
                    if level == "edit" and (rule.check in checks.ROLE_CHECKS or (
                            rule.check is checks.import_rule
                            and ctx.policy.import_groups(checks.import_kind(path, body)) is None)):
                        return user.any
                    return bool(rule.check(ctx, m, body))
        if method == "GET":
            return user.any
        return user.any if level == "edit" else user.admin

    def is_public(self, path):
        return any(rule.check is None and rule.pattern.fullmatch(path) for rule in self.rules)

    def rule_check(self, method, path):
        method = normal_method(method)
        for rule in self.rules:
            if method in rule.methods and rule.pattern.fullmatch(path):
                return rule.check
        return None

    def explicit_rule(self, method, path):
        method = normal_method(method)
        return any(method in rule.methods and rule.pattern.fullmatch(path) for rule in self.rules)

    def admin_only(self, method, path):
        return self.rule_check(method, path) in (checks.admin, None)


ENGINE = AccessEngine()

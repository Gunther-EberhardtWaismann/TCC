from relowisa_shared import families

from .demand_rules import guess_family


def other_family(family, user):
    return bool(family) and family not in user.families


class MaterialFilter:

    def __init__(self, allowed, registered, user, describe, words=None):
        self.allowed = allowed
        self.registered = registered
        self.user = user
        self.describe = describe
        self.words = words
        self.cache = {}

    def __call__(self, code):
        code = str(code or "").strip()
        if code in self.allowed:
            return True
        if code in self.registered:
            return False
        if code not in self.cache:
            self.cache[code] = families.normalize(guess_family(self.describe(code), self.words)) in self.user.families
        return self.cache[code]

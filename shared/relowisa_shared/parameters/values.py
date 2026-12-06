import hashlib
import threading
from types import MappingProxyType

from .catalog import BY_KEY, PARAMETERS
from .kinds import decoded, text_of

PREFIX = "param."


def setting_key(key):
    return PREFIX + key


class ParameterSet:

    def __init__(self, stored=None):
        stored = stored or {}
        self._values = MappingProxyType({p.key: decoded(p, stored.get(setting_key(p.key))) for p in PARAMETERS})

    def __getitem__(self, key):
        return self._values[key]

    def get(self, key):
        return self._values[key]

    def values(self):
        return self._values

    def changed(self, key):
        return self._values[key] != BY_KEY[key].default

    def text(self, key):
        return text_of(BY_KEY[key], self._values[key])

    def stamp(self, *prefixes):
        chosen = tuple((key, value) for key, value in sorted(self._values.items())
                       if not prefixes or key.startswith(prefixes))
        return hashlib.sha256(repr(chosen).encode("utf-8")).hexdigest()[:16]


DEFAULTS = ParameterSet()


class PolicyParameters:

    def __init__(self):
        self._lock = threading.Lock()
        self._seen = None
        self._set = DEFAULTS

    def of(self, policy):
        if policy is None:
            return DEFAULTS
        with self._lock:
            if policy is self._seen:
                return self._set
        found = ParameterSet(getattr(policy, "settings", None))
        with self._lock:
            self._seen, self._set = policy, found
        return found


class ParameterSource:

    def __init__(self, policies=None, reader=None):
        self._policies = policies
        self._reader = reader or PolicyParameters()

    def current(self):
        if self._policies is None:
            return DEFAULTS
        try:
            policy = self._policies.current()
        except Exception:
            return DEFAULTS
        return self._reader.of(policy)

    def get(self, key):
        return self.current().get(key)


FIXED = ParameterSource()
BY_POLICY = PolicyParameters()


def for_policy(policy):
    return BY_POLICY.of(policy)


def for_request():
    from ..web import context
    ctx = context.current()
    return for_policy(ctx.policy) if ctx is not None else DEFAULTS

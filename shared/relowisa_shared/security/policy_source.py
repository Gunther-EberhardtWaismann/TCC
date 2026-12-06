import os
import threading
import time

from .policy import EMPTY_POLICY, Policy

TTL = 5


def seconds_from(name, default):
    try:
        return max(0.0, float(os.environ.get(name, default)))
    except ValueError:
        return default


class PolicySource:

    def __init__(self, fetch, ttl=TTL):
        self._fetch = fetch
        self._ttl = ttl
        self._lock = threading.Lock()
        self._policy = None
        self._at = 0.0
        self._version = 0
        self._loaded_version = -1

    def invalidate(self):
        with self._lock:
            self._version += 1

    def current(self):
        now = time.monotonic()
        with self._lock:
            policy = self._policy
            if policy is not None and self._loaded_version == self._version and now - self._at < self._ttl:
                return policy
            version = self._version
        try:
            fresh = Policy(self._fetch())
        except Exception:
            fresh = policy or EMPTY_POLICY
        with self._lock:
            self._policy = fresh
            self._loaded_version = version
            self._at = now
        return fresh


def remote_policy_source(client):
    return PolicySource(lambda: client.get_json("/internal/policy"), seconds_from("RELOWISA_POLICY_TTL", TTL))

import json
import os
import sqlite3
import threading

from relowisa_shared.parameters import for_policy
from relowisa_shared.platform import ADMIN_GROUP, GROUP_FAMILY_MAP, OPERATOR_GROUP
from relowisa_shared.security.auth_mode import auth_mode
from relowisa_shared.security.principal import Session
from relowisa_shared.security.principal_factory import build_principal, with_directory_groups
from relowisa_shared.timekeeping import clock

from ..repositories import codes_repository
from .claims import decode_principal


def configured_pairs():
    raw = os.environ.get("RELOWISA_GROUP_IDS", "").strip()
    pairs = {}
    if not raw:
        return pairs
    if raw.startswith("{"):
        try:
            return {str(k).strip(): str(v).strip() for k, v in json.loads(raw).items()}
        except (ValueError, AttributeError):
            return {}
    for part in raw.replace("\n", ";").replace(",", ";").split(";"):
        name, _, guid = part.partition("=")
        if name.strip() and guid.strip():
            pairs[name.strip()] = guid.strip()
    return pairs


def known_groups(policy):
    names = [ADMIN_GROUP, *GROUP_FAMILY_MAP, OPERATOR_GROUP]
    names += [n for n in policy.group_names() if n not in names]
    return names


def group_ids(policy):
    written = policy.entra_map()
    pairs = configured_pairs()
    if not pairs:
        return dict(written)
    wanted = {name.upper(): name for name in known_groups(policy)}
    found = {guid.lower(): wanted[name.upper()] for name, guid in pairs.items() if name.upper() in wanted}
    found.update(written)
    return found


def sort_groups(values, policy):
    by_id, by_name = group_ids(policy), {n.upper(): n for n in known_groups(policy)}
    by_id.update({k.rsplit("\\", 1)[-1]: v for k, v in list(by_id.items())})
    names, unknown = set(), set()
    for value in values:
        key = str(value).strip()
        short = key.rsplit("\\", 1)[-1]
        if key.lower() in by_id or short.lower() in by_id:
            names.add(by_id.get(key.lower()) or by_id[short.lower()])
        elif short.upper() in by_name:
            names.add(by_name[short.upper()])
        elif key:
            unknown.add(key)
    return names, unknown


def names_of(values, policy):
    return sort_groups(values, policy)[0]


def codes_of(values, policy, limit=None):
    limit = int(for_policy(policy)["lists.unknown_groups"]) if limit is None else limit
    known, unknown = [], []
    for value in sorted({str(v).strip() for v in values if str(v).strip()}, key=str.lower):
        (known if sort_groups([value], policy)[0] else unknown).append(value)
    return tuple(known + unknown[:limit])


class TouchRegistry:

    def __init__(self):
        self._lock = threading.Lock()
        self._seen = {}

    def new_codes(self, codes, today):
        with self._lock:
            return tuple(code for code in codes if self._seen.get(code) != today)

    def remember(self, codes, today):
        with self._lock:
            for code in codes:
                self._seen[code] = today


class PrincipalService:

    def __init__(self, database, policies, touched=None):
        self.database = database
        self.policies = policies
        self.touched = touched or TouchRegistry()

    def from_headers(self, policy, question):
        if not question.get("auth_enabled"):
            return build_principal(policy, authenticated=False, reason="auth_disabled"), ()
        value = question.get("principal") or ""
        if not value:
            return build_principal(policy, authenticated=False, reason="no_header"), ()
        claims = decode_principal(value)
        if claims is None:
            return build_principal(policy, authenticated=False, reason="no_header"), ()
        user = with_directory_groups(policy, names_of(claims.groups, policy), True, claims.overage)
        return user, codes_of(claims.groups, policy)

    @staticmethod
    def simulated(policy, value):
        kind, _, key = (value or "").partition(":")
        if kind != "g" or not key.isdigit() or int(key) not in policy.groups:
            return None
        return build_principal(policy, [policy.groups[int(key)]["name"]]).with_changes(simulated=True)

    def signed_in(self, policy, question):
        chosen = auth_mode()
        if chosen == "off":
            return build_principal(policy, [ADMIN_GROUP]), ()
        if chosen == "dev":
            values = os.environ.get("RELOWISA_DEV_GROUPS", "").split(",")
            return with_directory_groups(policy, names_of(values, policy)), codes_of(values, policy)
        return self.from_headers(policy, question)

    def resolve(self, question):
        policy = self.policies.current()
        real, codes = self.signed_in(policy, question)
        user = real
        if real.admin and real.authenticated:
            try:
                other = self.simulated(policy, question.get("simulate"))
            except Exception:
                other = None
            if other is not None:
                user = other
        if user.authenticated and not user.simulated:
            self.touch(policy, codes)
        return Session(user=user, real=real)

    def touch(self, policy, codes):
        if not codes:
            return
        zone = policy.plant_zone(None, clock.DEFAULT_ZONE)
        today = clock.now(zone).strftime("%Y-%m-%d")
        fresh = self.touched.new_codes(codes, today)
        if not fresh:
            return
        try:
            with self.database.writing() as conn:
                codes_repository.record(conn, fresh, today)
        except sqlite3.Error:
            return
        self.touched.remember(fresh, today)

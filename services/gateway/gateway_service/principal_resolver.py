import hashlib
from http.cookies import CookieError, SimpleCookie

from relowisa_shared.caching import TtlCache
from relowisa_shared.security.auth_mode import easy_auth_enabled
from relowisa_shared.security.principal import Principal, Session

SIMULATE_COOKIE = "relowisa-simulate"
PRINCIPAL = "HTTP_X_MS_CLIENT_PRINCIPAL"
CACHE_SECONDS = 15
UNAVAILABLE = Session(user=Principal(authenticated=False, reason="identity_unavailable"),
                      real=Principal(authenticated=False, reason="identity_unavailable"))


def cookie_value(environ, name):
    raw = environ.get("HTTP_COOKIE", "")
    if not raw:
        return ""
    try:
        jar = SimpleCookie()
        jar.load(raw)
    except CookieError:
        return ""
    morsel = jar.get(name)
    return morsel.value if morsel else ""


class PrincipalResolver:

    def __init__(self, identity, ttl=CACHE_SECONDS):
        self.identity = identity
        self.cache = TtlCache(ttl, size=2048)

    def question(self, environ):
        return {"principal": environ.get(PRINCIPAL, ""), "auth_enabled": easy_auth_enabled(),
                "simulate": cookie_value(environ, SIMULATE_COOKIE)}

    def resolve(self, environ):
        question = self.question(environ)
        key = hashlib.sha256(repr(sorted(question.items())).encode("utf-8")).hexdigest()

        def ask():
            return Session.from_dict(self.identity.post_json("/internal/principal", question))
        try:
            return self.cache.get(key, ask)
        except Exception:
            return UNAVAILABLE

    def forget(self):
        self.cache.clear()

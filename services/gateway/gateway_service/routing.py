import re

from relowisa_shared.platform import LEGACY_URLS

LEGACY = "|".join(re.escape(prefix.lstrip("/")) for prefix in LEGACY_URLS)

TABLE = (
    (r"/admin/needs-families(/.*)?", "planning"),
    (r"/admin/schedule-(boxes|type)(/.*)?", "planning"),
    (r"/admin/finished-materials(/.*)?", "planning"),
    (r"/admin/machine-processes(/.*)?", "production"),
    (r"/admin/carousels(/.*)?", "production"),
    (r"/admin/terminal(/.*)?", "activity"),
    (r"/admin(/.*)?", "identity"),
    (r"/plant", "identity"),
    (r"/departments(/.*)?", "identity"),
    (r"/audit(/.*)?", "activity"),
    (r"/assistant(/.*)?", "assistant"),
    (r"/indicators/requirements", "planning"),
    (r"/indicators(/.*)?", "production"),
    (r"/(oee|areas)(/.*)?", "production"),
    (r"/imports/(oee-history|process-goals|confirmations)", "production"),
    (r"/imports/template/(oee_history|process_goals|confirmations)\.(xlsx|db)", "production"),
    (r"/(tabs|about|error|language|query|database)?", "portal"),
    (r"/(%s)(/.*)?" % LEGACY, "portal"),
    (r"/.*", "planning"),
)

ROUTES = tuple((re.compile(pattern), service) for pattern, service in TABLE)


def service_for(path):
    for pattern, service in ROUTES:
        if pattern.fullmatch(path):
            return service
    return "planning"

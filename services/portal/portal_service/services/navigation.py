from relowisa_shared.i18n import CODES
from relowisa_shared.parameters import DEFAULTS
from relowisa_shared.platform import LEGACY_CREATE, LEGACY_URLS


def safe_target(target):
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return "/"
    return target


def tab_urls(values, most=DEFAULTS["lists.top_tabs"]):
    return [u for u in values if u.startswith("/") and not u.startswith("//")][:int(most)]


def valid_language(code):
    return code in CODES


def legacy_target(prefix, path):
    return LEGACY_CREATE.get(path.rstrip("/")) or LEGACY_URLS[prefix]

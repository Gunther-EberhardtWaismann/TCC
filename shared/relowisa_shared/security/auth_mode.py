import os

MODES = ("off", "azure", "dev")


def auth_mode():
    chosen = os.environ.get("RELOWISA_AUTH", "").strip().lower()
    if chosen in MODES:
        return chosen
    if os.environ.get("RELOWISA_DEV_GROUPS"):
        return "dev"
    return "azure" if os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("CONTAINER_APP_NAME") else "off"


def easy_auth_enabled():
    return (os.environ.get("WEBSITE_AUTH_ENABLED", "").strip().lower() == "true"
            or bool(os.environ.get("RELOWISA_TRUST_HEADER")))

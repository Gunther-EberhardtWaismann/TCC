from dataclasses import dataclass
from types import MappingProxyType

SERVICES = ("identity", "activity", "production", "planning")
PRODUCTION_KINDS = ("oee_history", "process_goals", "confirmations")
KINDS = ", ".join("'%s'" % kind for kind in PRODUCTION_KINDS)


@dataclass(frozen=True)
class Origin:
    table: str
    where: str = ""
    note: str = ""


SPECIAL = MappingProxyType({
    ("identity", "app_settings"): Origin("app_settings", "`key` LIKE 'admin.%'", "administration settings only"),
    ("planning", "planning_settings"): Origin("app_settings", "`key` NOT LIKE 'admin.%'", "planning settings"),
    ("planning", "import_log"): Origin("import_log", "kind NOT IN (%s)" % KINDS, "planning imports only"),
    ("production", "production_import_log"): Origin("import_log", "kind IN (%s)" % KINDS, "production imports only"),
})
SHARED_COPIES = (("planning", "planning_settings"), ("production", "production_import_log"))


def origin_of(service, table):
    return SPECIAL.get((service, table), Origin(table))


def database_of(prefix, service):
    return "%s_%s" % (prefix, service)


from relowisa_shared.security.imports_catalog import KIND_TITLES

from ..domain import import_hub
from ..repositories import routing_repository, sap_kanban_repository, stock_limits_repository
from . import import_templates


class ImportHub:

    def __init__(self, database, journal, production):
        self.database = database
        self.journal = journal
        self.production = production

    def own_counts(self):
        with self.database.reading() as conn:
            counts = {"stock_limits": stock_limits_repository.count(conn)}
            counts.update(sap_kanban_repository.counts(conn))
            log = routing_repository.import_log(conn)
        for kind, table in import_templates.SAP_KINDS.items():
            entry = log.get(table)
            counts[kind] = entry["rows"] if entry else 0
        return counts

    def page(self, allowed):
        remote = self.production.summary()
        last, last_ok = import_hub.merged_logs(self.journal.latest(), remote)
        counts = self.own_counts()
        counts.update({k: (remote.get("counts") or {}).get(k, 0) for k in import_hub.PRODUCTION_COUNTS})
        return {"groups": import_hub.card_groups(allowed), "last": last, "last_ok": last_ok, "counts": counts,
                "log": import_hub.merged_recent(self.journal.recent(), remote.get("recent")), "titles": KIND_TITLES,
                "months": remote.get("months") or [], "exts": import_templates.extensions()}

    def save_limits(self, rows):
        with self.database.writing() as conn:
            stock_limits_repository.replace(conn, rows)
        return len(rows)

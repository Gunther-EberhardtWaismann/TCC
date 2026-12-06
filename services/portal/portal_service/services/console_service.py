from relowisa_shared.parameters import for_request
from relowisa_shared.service.sql_console import checked_statement

SERVICE_LABELS = (("planning", "Planning"), ("production", "Production"), ("identity", "Identity and access"),
                  ("activity", "Activity and audit"))


class ConsoleService:

    def __init__(self, clients):
        self.clients = clients

    @staticmethod
    def services():
        return SERVICE_LABELS

    def chosen(self, name):
        return name if name in self.clients else SERVICE_LABELS[0][0]

    def run(self, session, service, text):
        statement, error = checked_statement(text)
        empty = {"columns": [], "rows": [], "truncated": False, "error": error,
                 "limit": int(for_request()["lists.sql_rows"])}
        if not statement or error:
            return empty
        try:
            return self.clients[self.chosen(service)].post_json("/internal/query", {"statement": statement}, session)
        except Exception as exc:
            return dict(empty, error=str(exc))

    def databases(self, session):
        found = []
        for name, label in SERVICE_LABELS:
            try:
                data = self.clients[name].get_json("/internal/database", session) or {}
                found.append({"service": name, "label": label, "name": data.get("name", ""),
                              "size": int(data.get("size") or 0), "tables": data.get("tables") or [], "error": "",
                              "tls": data.get("tls") or {}})
            except Exception as exc:
                found.append({"service": name, "label": label, "name": "", "size": 0, "tables": [],
                              "error": str(exc), "tls": {}})
        return found

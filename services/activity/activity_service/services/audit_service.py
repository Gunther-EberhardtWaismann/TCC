import io

from openpyxl import Workbook

from relowisa_shared import retention

from ..repositories import audit_repository


class AuditService:

    def __init__(self, database, policies, recorder):
        self.database = database
        self.policies = policies
        self.recorder = recorder

    def page(self, text):
        policy = self.policies.current()
        with self.database.reading() as conn:
            log = audit_repository.entries(conn, text)
            total = audit_repository.total(conn)
        return {"log": log, "total": total, "audit_months": retention.audit_months(policy),
                "log_days": retention.log_days(policy)}

    def purge(self):
        return self.recorder.purge_now()

    def recent_changes(self, limit):
        with self.database.reading() as conn:
            return audit_repository.recent_changes(conn, limit)

    def workbook(self):
        with self.database.reading() as conn:
            entries = audit_repository.export_entries(conn)
        wb = Workbook()
        ws = wb.active
        ws.title = "Audit log"
        ws.append(["When", "Method", "Path", "Status"])
        for row in entries:
            ws.append(row)
        buffer = io.BytesIO()
        wb.save(buffer)
        return buffer.getvalue()

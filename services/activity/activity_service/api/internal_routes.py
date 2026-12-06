from relowisa_shared.service.internal import body, reply
from relowisa_shared.web.forms import query, to_int


class InternalRoutes:

    def __init__(self, recorder, audit):
        self.recorder = recorder
        self.audit = audit

    def register(self, app):
        app.route("/internal/events", "POST", self.events)
        app.route("/internal/audit/recent", "GET", self.recent)

    def events(self):
        events = [e for e in body().get("events") or [] if isinstance(e, dict)]
        return reply({"stored": self.recorder.record(events) if events else 0})

    def recent(self):
        return reply(self.audit.recent_changes(min(100, to_int(query("limit")) or 12)))

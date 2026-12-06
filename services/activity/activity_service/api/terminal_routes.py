from relowisa_shared.events import LEVELS
from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, to_int
from relowisa_shared.web.responses import as_json


class TerminalRoutes:

    def __init__(self, terminal, views):
        self.terminal = terminal
        self.views = views

    def register(self, app):
        app.route("/admin/terminal", "GET", guarded("Administration error")(self.page))
        app.route("/admin/terminal/feed", "GET", self.feed)

    def page(self):
        return self.views.render("admin_terminal", tabs=ADMIN_TABS, tab="terminal", levels=LEVELS,
                                 days=self.terminal.days())

    def feed(self):
        try:
            data = self.terminal.feed(after=to_int(query("after")), level=query("level"), source=query("source"),
                                      text=query("q"),
                                      limit=min(2000, to_int(query("limit")) or 500))
        except Exception as exc:
            return as_json({"error": str(exc)}, 500)
        return as_json(data)

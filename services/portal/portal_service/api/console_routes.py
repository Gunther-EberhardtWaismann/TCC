from bottle import request

from relowisa_shared.parameters import for_request
from relowisa_shared.web import context
from relowisa_shared.web.forms import form, query


class ConsoleRoutes:

    def __init__(self, console, views):
        self.console = console
        self.views = views

    def register(self, app):
        app.route("/query", ["GET", "POST"], self.sql_query)
        app.route("/database", "GET", self.databases)

    def sql_query(self):
        posted = request.method == "POST"
        service = self.console.chosen(form("service") if posted else query("service"))
        text = form("query") if posted else ""
        result = {"columns": [], "rows": [], "truncated": False, "error": None,
                  "limit": int(for_request()["lists.sql_rows"])}
        if posted:
            result = self.console.run(context.require().session, service, text)
        return self.views.render("query", text=text, rows=result["rows"], columns=result["columns"],
                                 error=result["error"], truncated=result["truncated"], limit=result["limit"],
                                 services=self.console.services(), service=service)

    def databases(self):
        scheme = str(request.headers.get("X-Forwarded-Proto") or request.urlparts.scheme or "http")
        return self.views.render("database", databases=self.console.databases(context.require().session),
                                 scheme=scheme.split(",")[0].strip().lower())

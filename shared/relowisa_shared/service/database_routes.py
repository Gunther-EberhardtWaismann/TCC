from .internal import body, reply, session
from .sql_console import SqlConsole


class DatabaseRoutes:

    def __init__(self, database):
        self.console = SqlConsole(database)

    def register(self, app):
        app.route("/internal/database", "GET", self.overview)
        app.route("/internal/query", "POST", self.query)

    @staticmethod
    def allowed():
        return session().user.admin

    def overview(self):
        if not self.allowed():
            return reply({"error": "administrators only"}, 403)
        return reply(self.console.overview())

    def query(self):
        if not self.allowed():
            return reply({"error": "administrators only"}, 403)
        return reply(self.console.run(str(body().get("statement") or "")))

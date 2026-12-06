from relowisa_shared.web import context
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import XLSX, download, go


class AuditRoutes:

    def __init__(self, audit, views):
        self.audit = audit
        self.views = views

    def register(self, app):
        app.route("/audit", "GET", self.page)
        app.route("/audit/purge", "POST", self.purge)
        app.route("/audit/export.xlsx", "GET", self.export)

    def page(self):
        data = self.audit.page(query("q"))
        return self.views.render("audit", q=query("q"), notice=query("notice"), **data)

    def purge(self):
        self.audit.purge()
        go("/audit", "import_done")

    def export(self):
        stamp = context.actor().now().strftime("%Y%m%d")
        return download(self.audit.workbook(), f"audit_{stamp}.xlsx", XLSX)

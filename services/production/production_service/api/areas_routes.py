from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list, to_int
from relowisa_shared.web.responses import go
from relowisa_shared.web.template_kit import family_choices


class AreasRoutes:

    def __init__(self, areas, views):
        self.areas = areas
        self.views = views

    def register(self, app):
        app.route("/areas", "GET", guarded("Areas error")(self.page))
        app.route("/areas", "POST", guarded("Areas error")(self.save))

    def page(self):
        ctx = context.require()
        data = self.areas.page(ctx.actor(), ctx.scope)
        return self.views.render("areas", areas=data["areas"], machines=data["machines"],
                                 family_options=family_choices())

    def save(self):
        ctx = context.require()
        self.areas.act(form("action"), to_int(form("area_id")), form, form_list, ctx.actor(), ctx.scope)
        go("/areas", "areas_saved")

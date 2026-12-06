import traceback

from bottle import request

from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, to_float, to_int
from relowisa_shared.web.responses import fail, go

from ..presenters.oee_displays import displays
from ..repositories.parameters_repository import PARAMETER_SCOPE
from . import master_forms


class ParameterRoutes:

    def __init__(self, parameters, views):
        self.parameters = parameters
        self.views = views

    def register(self, app):
        app.route("/parameters", "GET", self.listing)
        app.route("/parameters/new", ["GET", "POST"], self.create)
        app.route("/parameters/<parameter_id:int>/edit", ["GET", "POST"], self.edit)
        app.route("/parameters/<parameter_id:int>/delete", "POST", self.delete)
        app.route("/pot-calendar/<machine_id:int>/<loop_num:int>/<month>", "GET", self.calendar)
        app.route("/pot-calendar/save", "POST", self.save_calendar)

    @guarded("Parameters")
    def listing(self):
        return self.views.render("parameters", parameters=self.parameters.listing(
            context.actor().scope_sql(PARAMETER_SCOPE)))

    def form_page(self, parameter, edit_mode, error):
        ctx = context.require()
        machines = self.parameters.machines_for(ctx.departments)
        shown = displays(machines, self.parameters.all_stats(), self.parameters.base_oee(), context.actor(),
                         self.parameters.display_rule())
        return self.views.render("parameter_form", parameter=parameter, machines=machines, edit_mode=edit_mode,
                                 error=error, displays=shown)

    def create(self):
        if request.method != "POST":
            return self.form_page(dict({"loop_num": 1, "pot_total": 0}, **self.parameters.proposed()), False, None)
        data = master_forms.parameter_values()
        if not data["machine_id"] or not data["loop_num"] or not form("evaluation_month"):
            return self.form_page(data, False, "Machine, loop and month are required.")
        existing = self.parameters.existing_id(data)
        if existing:
            go(f"/parameters/{existing}/edit")
        try:
            self.parameters.create(data, to_int(form("pot_days")), to_float(form("pot_total")),
                                   context.actor().stamp(micro=True))
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc) or "Could not create the parameters")
        go("/parameters", "parameter_created")

    def edit(self, parameter_id):
        if request.method == "POST":
            try:
                self.parameters.update(parameter_id, master_forms.parameter_values(), context.actor().stamp(micro=True))
            except Exception as exc:
                traceback.print_exc()
                fail(str(exc) or "Could not update the parameters")
            go("/parameters", "parameter_updated")
        parameter = self.parameters.by_id(parameter_id)
        if not parameter:
            fail("Parameters not found")
        return self.form_page(parameter, True, None)

    def delete(self, parameter_id):
        try:
            self.parameters.delete(parameter_id)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc) or "Could not delete the parameters")
        go("/parameters", "parameter_deleted")

    @guarded("Production calendar")
    def calendar(self, machine_id, loop_num, month):
        found = self.parameters.calendar(machine_id, loop_num, month, context.actor().today())
        if found is None:
            fail("Machine not found")
        return self.views.render("pot_calendar", machine=found["machine"], loop_num=loop_num, month=month,
                                 days=found["days"], holidays=found["holidays"])

    def save_calendar(self):
        try:
            self.parameters.save_calendar(to_int(form("machine_id")), to_int(form("loop_num")),
                                          form("month").zfill(2), master_forms.calendar_days(),
                                          context.actor().stamp(micro=True))
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc) or "Could not save the calendar")
        go("/parameters", "calendar_saved")

import traceback

from bottle import request

from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, to_int
from relowisa_shared.web.responses import fail, go

from ..repositories.machines_repository import MACHINE_SCOPE
from . import master_forms


class MachineRoutes:

    def __init__(self, catalog, views):
        self.catalog = catalog
        self.views = views

    def register(self, app):
        app.route("/machines", "GET", self.listing)
        app.route("/machines/new", ["GET", "POST"], self.create)
        app.route("/machines/<machine_id:int>/edit", ["GET", "POST"], self.edit)
        app.route("/machines/<machine_id:int>/delete", "POST", self.delete)

    @guarded("Machines")
    def listing(self):
        actor = context.actor()
        rows = self.catalog.listing(actor.scope_sql(MACHINE_SCOPE))
        for row in rows:
            row["department"] = actor.departments.machine_department(row["id"])
        return self.views.render("machines", machines=rows)

    def form_page(self, machine, edit_mode, error):
        return self.views.render("machine_form", machine=machine, edit_mode=edit_mode, error=error,
                                 loops=self.catalog.loops_for(context.require().departments))

    @staticmethod
    def posted():
        data = master_forms.machine_values()
        raw = form("department_id", None)
        user, policy = context.user(), context.policy()
        if raw is not None and (user.admin or user.managed_departments):
            chosen = to_int(raw)
            data["department_id"] = chosen if chosen in policy.departments and user.can_department(chosen) else None
        return data

    def create(self):
        if request.method != "POST":
            return self.form_page({}, False, None)
        data = self.posted()
        try:
            error = self.catalog.create(data, context.actor().new_row_plant())
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        if error:
            return self.form_page(dict(data, oee_base=data["oee_base"] * 100), False, error)
        go("/machines", "machine_created")

    def edit(self, machine_id):
        if request.method == "POST":
            data = self.posted()
            try:
                error = self.catalog.update(machine_id, data)
            except Exception as exc:
                traceback.print_exc()
                fail(str(exc))
            if error:
                return self.form_page(dict(data, oee_base=data["oee_base"] * 100, id=machine_id), True, error)
            go("/machines", "machine_updated")
        machine = self.catalog.by_id(machine_id)
        if not machine:
            fail("Machine not found")
        return self.form_page(dict(machine, oee_base=(machine["oee_base"] or 0) * 100), True, None)

    def delete(self, machine_id):
        try:
            self.catalog.delete(machine_id)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        go("/machines", "machine_deleted")

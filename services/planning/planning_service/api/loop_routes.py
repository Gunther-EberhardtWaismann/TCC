import traceback

from bottle import request, response

from relowisa_shared import families
from relowisa_shared.web import context
from relowisa_shared.web.forms import form
from relowisa_shared.web.responses import as_json, fail, go

from ..repositories.loops_repository import LOOP_SCOPE
from . import master_forms
from .department_guard import only_mine


class LoopRoutes:

    def __init__(self, catalog, parameters, views):
        self.catalog = catalog
        self.parameters = parameters
        self.views = views

    def register(self, app):
        app.route("/api/loops", "GET", self.api_loops)
        app.route("/loops", "GET", self.listing)
        app.route("/loops/new", ["GET", "POST"], self.create)
        app.route("/loops/<loop_id:int>/edit", ["GET", "POST"], self.edit)
        app.route("/loops/<loop_id:int>/delete", "POST", self.delete)
        app.route("/loops/<loop_id:int>/materials", "GET", self.materials)
        app.route("/loops/<loop_id:int>/machines", "GET", self.machines)
        app.route("/api/loops/<loop_id:int>/materials", "GET", self.api_materials)
        app.route("/api/loops/<loop_id:int>/machines", "GET", self.api_machines)
        app.route("/api/loops/<loop_id:int>/parameters", "GET", self.api_parameters)

    def api_loops(self):
        try:
            return as_json({"success": True, "loops": self.catalog.api_rows()})
        except Exception as exc:
            return as_json({"success": False, "error": str(exc)})

    def listing(self):
        try:
            rows = self.catalog.listing(context.actor().scope_sql(LOOP_SCOPE))
            return self.views.render("loops", loops=rows, error=None)
        except Exception as exc:
            traceback.print_exc()
            return self.views.render("loops", loops=[], error=f"Could not load loops: {exc}")

    def form_page(self, loop, edit_mode, error):
        return self.views.render("loop_form", loop=loop, edit_mode=edit_mode, error=error,
                                 controllers=only_mine(self.catalog.controller_options()))

    def posted(self):
        number, description, owner, family, controllers = master_forms.loop_fields()
        return self.catalog.values(number, description, owner, families.normalize(family), controllers)

    def create(self):
        if request.method != "POST":
            return self.form_page({}, False, None)
        values = self.posted()
        try:
            error = self.catalog.create(values, context.actor().new_row_plant(), context.actor().stamp())
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        if error:
            return self.form_page(dict(values, number=values["number"] or ""), False, error)
        go("/loops", "loop_created")

    def found(self, loop_id):
        loop = self.catalog.by_id(loop_id)
        if not loop:
            fail("Loop not found")
        return loop

    def edit(self, loop_id):
        loop = self.found(loop_id)
        if request.method != "POST":
            return self.form_page(loop, True, None)
        values = self.posted()
        try:
            error = self.catalog.update(loop, values)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        if error:
            return self.form_page(dict(loop, **values), True, error)
        go("/loops", "loop_updated")

    def delete(self, loop_id):
        loop = self.found(loop_id)
        try:
            machines = self.catalog.active_machines(loop)
            if machines and form("confirm") != "1":
                return self.views.render("loop_confirm_delete", loop=loop, machines=machines)
            self.catalog.delete(loop)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        go("/loops", "loop_deleted")

    def materials(self, loop_id):
        loop = self.found(loop_id)
        return self.views.render("loop_materials", loop=loop, materials=self.catalog.materials(loop))

    def machines(self, loop_id):
        loop = self.found(loop_id)
        return self.views.render("loop_machines", loop=loop, machines=self.catalog.machines(loop))

    def api_loop(self, loop_id):
        loop = self.catalog.by_id(loop_id)
        if not loop:
            response.status = 404
        return loop

    def api_materials(self, loop_id):
        loop = self.api_loop(loop_id)
        if not loop:
            return as_json({"success": False, "error": "Loop not found"}, 404)
        rows = self.catalog.api_materials(loop)
        return as_json({"success": True, "materials": rows, "total": len(rows)})

    def api_machines(self, loop_id):
        loop = self.api_loop(loop_id)
        if not loop:
            return as_json({"success": False, "error": "Loop not found"}, 404)
        rows = self.catalog.api_machines(loop)
        return as_json({"success": True, "machines": rows, "total": len(rows)})

    def api_parameters(self, loop_id):
        loop = self.api_loop(loop_id)
        if not loop:
            return as_json({"success": False, "error": "Loop not found"}, 404)
        rows = self.catalog.api_parameters(loop, self.parameters.overlay)
        return as_json({"success": True, "parameters": rows, "total": len(rows)})

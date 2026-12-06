import traceback

from bottle import redirect, request

from relowisa_shared.security.departments import DepartmentView
from relowisa_shared.security.importer import importer
from relowisa_shared.spreadsheets import read_excel_fast, read_upload
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.formatting import query_string
from relowisa_shared.web.forms import form, json_body, query, to_int
from relowisa_shared.web.responses import XLSX, as_json, download, fail, go

from ..readers import material_sheet
from ..readers.cycle_sheet import read_cycle_times
from ..repositories.materials_repository import MATERIAL_SCOPE
from . import master_forms
from .import_redirects import back_to_imports
from .sheets import workbook_bytes

MANUAL_LINK = ("Materials are no longer linked to machines by hand: the platform distributes them by family, MRP "
               "controller, nominal size and capacity (Planning › Machine distribution).")


class MaterialRoutes:

    def __init__(self, catalog, importer_service, cycle_times, demand, views):
        self.catalog = catalog
        self.importer = importer_service
        self.cycle_times = cycle_times
        self.demand = demand
        self.views = views

    def register(self, app):
        app.route("/materials", "GET", self.listing)
        app.route("/materials/assign", "POST", self.assign)
        app.route("/materials/sync-demand", "POST", self.sync_demand)
        app.route("/materials/new", ["GET", "POST"], self.create)
        app.route("/materials/<material_id:int>/edit", ["GET", "POST"], self.edit)
        app.route("/materials/<material_id:int>/delete", "POST", self.delete)
        app.route("/materials/import/preview", "POST", self.import_preview)
        app.route("/materials/import", "POST", self.import_rows)
        app.route("/materials/cycle-times", "POST", self.cycle_times_json)
        app.route("/imports/cycle-times", "POST", self.cycle_times_card)
        app.route("/materials/cycle-times-template.xlsx", "GET", self.cycle_template)
        app.route("/materials/existing", "GET", self.existing)
        app.route("/materials/template.xlsx", "GET", self.template)
        app.route("/materials/export.xlsx", "GET", self.export)

    @staticmethod
    def scope():
        return context.actor().scope_sql(MATERIAL_SCOPE, "/materials")

    @guarded("Materials")
    def listing(self):
        filters = master_forms.material_filters()
        page = self.catalog.listing(filters, to_int(query("page"), 1), self.scope(), context.require().departments)
        base = query_string(**filters)
        return self.views.render("materials", filters=filters, base=(base[1:] + "&") if base else "",
                                 back=request.query_string, done=query("done"), skipped=query("skipped"),
                                 today=context.actor().now(), **page)

    @staticmethod
    def assign():
        fail(MANUAL_LINK)

    def sync_demand(self):
        try:
            self.demand.sync(form("year") or None, context.actor().now())
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        go("/materials", "demand_synced")

    def editable_machines(self):
        return self.catalog.machines_for(context.require().departments)

    def form_page(self, material, edit_mode, error):
        machines = self.editable_machines()
        cycles = self.catalog.cycle_rows(material.get("material", "") if edit_mode else "",
                                         {m["id"] for m in machines})
        return self.views.render("material_form", material=material, machines=machines, cycle_rows=cycles,
                                 edit_mode=edit_mode, error=error)

    def create(self):
        if request.method != "POST":
            return self.form_page({}, False, None)
        data = master_forms.material_values()
        editable = {m["id"] for m in self.editable_machines()}
        try:
            error = self.catalog.create(data, context.actor().new_row_plant(),
                                        master_forms.machine_cycle_values(editable), editable)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc) or "Could not create the material")
        if error:
            return self.form_page(data, False, error)
        go("/materials", "material_created")

    def edit(self, material_id):
        if request.method == "POST":
            editable = {m["id"] for m in self.editable_machines()}
            try:
                self.catalog.update(material_id, master_forms.material_values(),
                                    master_forms.machine_cycle_values(editable), editable)
            except Exception as exc:
                traceback.print_exc()
                fail(str(exc) or "Could not update the material")
            go("/materials", "material_updated")
        material = self.catalog.by_id(material_id)
        if not material:
            fail("Material not found")
        return self.form_page(material, True, None)

    def delete(self, material_id):
        try:
            self.catalog.delete(material_id)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc) or "Could not delete the material")
        go("/materials", "material_deleted")

    def import_preview(self):
        upload = request.files.get("file")
        if not upload or not upload.filename.lower().endswith(material_sheet.EXTENSIONS):
            return as_json({"success": False, "message": "Please choose an Excel file (.xlsx)."})
        try:
            found = self.importer.preview(read_excel_fast(upload.file))
        except ValueError as exc:
            return as_json({"success": False, "message": str(exc)})
        except Exception as exc:
            traceback.print_exc()
            return as_json({"success": False, "message": f"Could not read the file: {exc}"})
        if not found["rows"]:
            return as_json({"success": False, "message": "No row with a valid material code was found."})
        return as_json(dict(found, success=True))

    def import_rows(self):
        items = (json_body() or {}).get("materials")
        if not isinstance(items, list) or not items:
            return as_json({"success": False, "message": "No data received for import."})
        try:
            return as_json(self.importer.save(items, self.import_view(), context.actor().stamp()))
        except Exception as exc:
            traceback.print_exc()
            return as_json({"success": False, "message": f"Server error: {str(exc)[:200]}"})

    @staticmethod
    def import_view():
        ctx = context.require()
        return DepartmentView(ctx.policy, importer(ctx.user), ctx.scope, lambda: ctx.runtime.machine_codes(ctx))

    def cycle_result(self):
        upload = request.files.get("file")
        if not upload or not upload.filename.lower().endswith(material_sheet.EXTENSIONS):
            return {"success": False, "message": "Please choose an Excel file (.xlsx)."}
        try:
            values, invalid, per_machine = read_cycle_times(read_upload(upload))
            return self.cycle_times.save(values, invalid, self.import_view(), upload.filename,
                                         context.actor().stamp(), per_machine)
        except ValueError as exc:
            return {"success": False, "message": str(exc)}
        except Exception as exc:
            traceback.print_exc()
            return {"success": False, "message": f"Could not read the file: {exc}"}

    def cycle_times_json(self):
        return as_json(self.cycle_result())

    def cycle_times_card(self):
        result = self.cycle_result()
        if not result.get("success"):
            back_to_imports(result.get("message", "Import failed."))
        go("/imports", "import_done")

    @staticmethod
    def cycle_template():
        redirect("/imports/template/cycle_times.xlsx")

    @staticmethod
    def template():
        redirect("/imports/template/material_attributes.xlsx")

    def existing(self):
        try:
            return as_json({"success": True, "materials": self.catalog.codes()})
        except Exception as exc:
            return as_json({"success": False, "message": str(exc)})

    def export(self):
        rows = self.catalog.export_rows(self.scope())
        columns = material_sheet.IMPORT_COLUMNS
        lines = [[row.get(col) if col != "machine_code" else row.get("machine_code") or "" for col in columns]
                 for row in rows]
        return download(workbook_bytes("Materials", columns, lines), "materials.xlsx", XLSX)

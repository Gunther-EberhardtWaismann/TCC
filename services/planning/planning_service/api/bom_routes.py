from datetime import datetime

from bottle import request

from relowisa_shared.spreadsheets import EXCEL_EXTENSIONS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, query, to_int
from relowisa_shared.web.responses import XLSX, as_json, download, fail, go

from ..domain import bom_tree, sap_tables
from ..presenters.missing_descriptions import workbook


class BomRoutes:

    def __init__(self, tables, jobs, builder, catalog, explorer, nominal, discs, areas, warmup, views):
        self.tables = tables
        self.jobs = jobs
        self.builder = builder
        self.catalog = catalog
        self.explorer = explorer
        self.nominal = nominal
        self.discs = discs
        self.areas = areas
        self.warmup = warmup
        self.views = views

    def register(self, app):
        app.route("/bom/import", "POST", self.import_files)
        app.route("/bom/import/status", "GET", self.import_status)
        app.route("/bom/rebuild", "POST", self.rebuild)
        app.route("/bom", "GET", self.page)
        app.route("/material", "GET", self.lookup)
        app.route("/material/<code>", "GET", self.material)
        app.route("/work-centers", "GET", self.work_centers)
        app.route("/work-centers/<code>", "GET", self.work_center)
        app.route("/materials/missing-descriptions", "GET", self.missing_descriptions)

    def import_files(self):
        uploads = [u for u in request.files.getall("files") if u and u.filename]
        if not uploads:
            return as_json({"success": False, "message": "Please choose an Excel file."})
        if len(uploads) > 1:
            return as_json({"success": False, "message": "Only one file at a time: choose the sheet of this card."})
        expect = sap_tables.canonical(form("table"))
        if expect not in sap_tables.TABLES:
            return as_json({"success": False, "message": "Unknown SAP table."})
        bad = [u.filename for u in uploads if not u.filename.lower().endswith(EXCEL_EXTENSIONS)]
        if bad:
            return as_json({"success": False, "message": "Only Excel files (.xlsx) are accepted: " + ", ".join(bad)})
        return as_json({"success": True, "job": self.jobs.start(expect, uploads, context.actor().zone_name)})

    def import_status(self):
        return as_json(self.jobs.status(query("job")))

    def rebuild(self):
        actor = context.actor()
        as_of = form("as_of") or actor.today().strftime("%Y-%m-%d")
        try:
            datetime.strptime(as_of, "%Y-%m-%d")
        except ValueError:
            fail("Invalid date.")
        if not self.tables.ready():
            fail("Load MAPL, PLKO, PLAS, PLMZ and STPO before rebuilding the BoM.")
        self.builder.rebuild(as_of, actor.stamp())
        self.warmup.start()
        go("/bom", "bom_rebuilt")

    @guarded("Bill of materials error")
    def page(self):
        build = self.catalog.build_info()
        base = {"log": self.tables.import_log(), "build": build, "sap_tables": sap_tables.SAP_TABLES,
                "labels": sap_tables.LABELS, "required": sap_tables.REQUIRED_FOR_BOM,
                "today": context.actor().today().strftime("%Y-%m-%d"), "mast": self.catalog.mast_summary()}
        empty = {"trees": [], "relation_rows": [], "info": {}, "descriptions": {}, "processes": {}, "page": 1,
                 "pages": 0, "total_items": 0, "not_found": [], "nominal_sizes": {}, "disc_summary": None,
                 "searched": False}
        if not build:
            return self.views.render("bom", view="tree", ready=False, summary={},
                                     filters={"material": "", "disc": ""}, direction="down", nominal_summary={},
                                     **dict(empty, **base))
        view = query("view", "tree")
        view = view if view in bom_tree.VIEWS else "tree"
        direction = "up" if query("direction") == "up" else "down"
        disc = bom_tree.disc_choice(query("disc"))
        filters = {"material": query("material"), "disc": disc}
        terms = bom_tree.parse_terms(filters["material"])
        common = dict(view=view, ready=True, summary=self.catalog.summary(), filters=filters, direction=direction,
                      nominal_summary=self.nominal.summary(), **base)
        if not terms and not disc:
            return self.views.render("bom", **dict(empty, **common))
        found = self.explorer.search(view, direction, disc, terms, max(1, to_int(query("page"), 1)))
        return self.views.render("bom", **dict(found, **common))

    @staticmethod
    def lookup():
        code = query("code").upper()
        if not code:
            go("/bom")
        go(f"/material/{code}")

    @guarded("Material details error")
    def material(self, code):
        code = code.strip().upper()
        view = context.require().departments
        if view.limited and self.catalog.department_of(code, view.policy) not in view.ids:
            fail("You cannot open this page: it belongs to another department or product family.")
        data = self.catalog.material_detail(code)
        related = [c["component"] for c in data["components"]] + [u["parent_material"] for u in data["used_in"]]
        descriptions = self.catalog.descriptions([code] + related)
        title = (data["registered"] or {}).get("description") or descriptions.get(code) or data["requirement_text"]
        return self.views.render("material_detail", code=code, d=data, title_text=title or "",
                                 descriptions=descriptions, component_info=self.catalog.material_info(related),
                                 status_labels=sap_tables.STATUS_LABELS, active="/bom",
                                 nominal=self.nominal.sizes([code]).get(code), disc_info=self.discs.info_of(code),
                                 aap_areas=self.areas.areas_of(code))

    @guarded("Work centers error")
    def work_centers(self):
        return self.views.render("work_centers", centers=self.catalog.work_centers(),
                                 loaded="CRHD" in self.tables.import_log())

    @guarded("Work center error")
    def work_center(self, code):
        page = max(1, to_int(query("page"), 1))
        search = query("q")
        detail = self.catalog.work_center_detail(code, page, 50, search)
        if not detail:
            fail("Work center not found")
        return self.views.render("work_center_detail", d=detail, page=page, pages=(detail["total"] + 49) // 50,
                                 search=search, code=code)

    @guarded("Missing descriptions error")
    def missing_descriptions(self):
        rows = self.catalog.missing_descriptions()
        terms = bom_tree.parse_terms(query("material"))
        if terms:
            rows = [r for r in rows if any(t in r["material"] for t in terms)]
        if query("format") == "xlsx":
            name = f"materials_without_description_{context.actor().today():%Y%m%d}.xlsx"
            return download(workbook(rows), name, XLSX)
        shown, page, pages, total = bom_tree.paged(rows, max(1, to_int(query("page"), 1)), 100)
        return self.views.render("missing_descriptions", rows=shown, total=total, page=page, pages=pages,
                                 filters={"material": query("material")},
                                 mara_log=self.tables.import_log().get("MAKT"))

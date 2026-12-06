import traceback

from relowisa_shared import families
from relowisa_shared.parameters import for_request
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list, query, to_float, to_int
from relowisa_shared.web.responses import fail, go

from ..domain.errors import PlanningError
from ..domain.nominal_sizes import sizes_of
from ..domain.npk import ALL_SUBCATEGORIES, SUBCATEGORIES


def family_link(path, family):
    return path + (f"?family={family}" if family else "")


def with_error(back, code):
    return back + ("&" if "?" in back else "?") + f"error={code}"


class EquipmentRoutes:

    def __init__(self, devices, sizes, npk_rules, views):
        self.devices = devices
        self.sizes = sizes
        self.npk = npk_rules
        self.views = views

    def register(self, app):
        app.route("/devices", "GET", self.device_page)
        app.route("/devices", "POST", self.device_save)
        app.route("/machine-sizes", "GET", self.sizes_page)
        app.route("/machine-sizes", "POST", self.sizes_save)
        app.route("/machine-sizes/<machine_id:int>/setup", "GET", self.setup_page)
        app.route("/machine-sizes/<machine_id:int>/setup", "POST", self.setup_save)
        app.route("/npk-rules", "GET", self.npk_page)
        app.route("/npk-rules", "POST", self.npk_save)

    @guarded("Devices error")
    def device_page(self):
        ctx = context.require()
        family = families.normalize(query("family")) or ""
        data = self.devices.page(family, to_int(query("edit")), ctx.scope, ctx.departments)
        return self.views.render("devices", family=family, families=ctx.departments.family_codes(), error=query("error"),
                                 **data)

    def device_save(self):
        ctx, actor = context.require(), context.actor()
        family = families.normalize(form("family"))
        back = family_link("/devices", family)
        values = {"id": to_int(form("id")), "action": form("action"), "code": form("code").strip().upper()[:40],
                  "nominal_size": to_int(form("nominal_size")), "quantity": to_int(form("quantity")),
                  "description": form("description")[:200], "active": 1 if form("active") else 0,
                  "stamp": actor.now().strftime("%Y-%m-%d %H:%M"), "machines": [to_int(v) for v in form_list("machine")]}
        try:
            saved = self.devices.save(family, values, ctx.user, ctx.scope)
        except PlanningError as exc:
            fail(str(exc))
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        if not saved:
            go(with_error(back, "fields"))
        print(f"Devices of {family} changed")
        go(back, "devices_saved")

    @guarded("Machine sizes error")
    def sizes_page(self):
        ctx = context.require()
        return self.views.render("machine_sizes", **self.sizes.page(ctx.scope, ctx.departments))

    def sizes_save(self):
        ctx = context.require()
        try:
            redistributed = self.sizes.save(form_list("can"), form_list("tag"), ctx.departments, context.actor().now())
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        go("/machine-sizes", "sizes_redistributed" if redistributed else "sizes_not_redistributed")

    @guarded("Setup times error")
    def setup_page(self, machine_id):
        found = self.sizes.setup(machine_id)
        if found is None:
            fail("Machine not found")
        return self.views.render("machine_setup", **found)

    def setup_save(self, machine_id):
        sizes = sizes_of(for_request())
        typed = {(a, b): to_float(form(f"t_{a}_{b}")) if form(f"t_{a}_{b}") != "" else ""
                 for a in sizes for b in sizes if a != b}
        fill = to_float(form("fill")) if form("fill") != "" else None
        try:
            saved = self.sizes.save_setup(machine_id, to_int(form("copy_from")), typed, form("symmetric") == "1", fill)
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        if not saved:
            fail("Machine not found")
        go(f"/machine-sizes/{machine_id}/setup", "setup_saved")

    @guarded("NPK rules error")
    def npk_page(self):
        ctx = context.require()
        family = families.normalize(query("family")) or ""
        data = self.npk.page(family, ctx.departments.families())
        values = for_request()
        return self.views.render("npk_rules", rules=data["rules"], covered=data["covered"],
                                 per_family=data["per_family"], rows=data["shown"][:int(values["lists.preview_rows"])],
                                 total_rows=len(data["shown"]), family=family, families=ctx.departments.family_codes(),
                                 sizes=list(sizes_of(values)),
                                 subcategories=SUBCATEGORIES, all_subcats=ALL_SUBCATEGORIES, error=query("error"))

    def npk_save(self):
        ctx, actor = context.require(), context.actor()
        family = families.normalize(form("family"))
        back = family_link("/npk-rules", family)
        if not family or not ctx.user.can_family(family):
            fail("You cannot change the rules of this family")
        try:
            if form("action") == "delete":
                changed = self.npk.delete(family, to_int(form("id")))
            else:
                values = {"id": to_int(form("id")), "nominal_size": to_int(form("nominal_size")),
                          "subcategory": form("subcategory").upper(), "npk": to_int(form("npk")),
                          "lot_size": to_int(form("lot_size"))}
                changed = self.npk.save(family, values, actor.stamp())
        except PlanningError as exc:
            go(with_error(back, str(exc)))
        except Exception as exc:
            traceback.print_exc()
            fail(str(exc))
        print(f"NPK rules of {family} saved: {changed} materials changed")
        go(back, "npk_saved")

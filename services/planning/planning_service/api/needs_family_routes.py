from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list, to_int
from relowisa_shared.web.responses import fail, go

from ..domain import needs_family_rules

FIELDS = ("name", "layout", "material_family", "disc_series", "supply_area", "area_scope")


def family_values():
    return {name: form(name) for name in FIELDS}


def chosen_groups(policy):
    return sorted({to_int(v) for v in form_list("group")} & set(policy.groups))


def selectable_groups(policy):
    return sorted((g for g in policy.groups.values() if g["active"] and not g.get("superadmin")),
                  key=lambda g: (not g.get("builtin"), g["name"]))


class NeedsFamilyRoutes:

    def __init__(self, families, views):
        self.families = families
        self.views = views

    def register(self, app):
        guard = guarded("Administration error")
        app.route("/admin/needs-families", "GET", guard(self.listing))
        app.route("/admin/needs-families", "POST", guard(self.create))
        app.route("/admin/needs-families/<family_id:int>", "GET", guard(self.detail))
        app.route("/admin/needs-families/<family_id:int>", "POST", guard(self.save))

    def page(self, name, **values):
        policy = context.require().policy
        return self.views.render(name, tabs=ADMIN_TABS, tab="needs", groups=selectable_groups(policy),
                                 group_names={g["id"]: g["name"] for g in policy.groups.values()},
                                 areas=self.families.known_areas(), layouts=needs_family_rules.LAYOUTS,
                                 material_families=needs_family_rules.MATERIAL_FAMILIES,
                                 scopes=needs_family_rules.SCOPES, series=needs_family_rules.SERIES, **values)

    def listing(self):
        rows = self.families.families()
        return self.page("admin_needs_families", families=rows, counts=self.families.member_counts(rows))

    def detail(self, family_id):
        found = self.families.by_id(family_id)
        if found is None:
            fail("Family not found.")
        members = len(self.families.area_materials(found["supply_area"])) if found["supply_area"] else None
        return self.page("admin_needs_family", f=found, members=members)

    def create(self):
        policy = context.require().policy
        family_id = self.families.create(family_values(), to_int(form("sort_order"), 0), 1 if form("active") else 0,
                                         chosen_groups(policy))
        go(f"/admin/needs-families/{family_id}", "admin_saved")

    def save(self, family_id):
        if form("action") == "delete":
            self.families.delete(family_id)
            go("/admin/needs-families", "admin_deleted")
        policy = context.require().policy
        self.families.update(family_id, family_values(), to_int(form("sort_order"), 0), 1 if form("active") else 0,
                             chosen_groups(policy))
        go(f"/admin/needs-families/{family_id}", "admin_saved")

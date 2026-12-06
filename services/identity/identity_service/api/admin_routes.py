from urllib.parse import parse_qs

from bottle import redirect, request, response

from relowisa_shared.platform import ADMIN_TABS, FOOTER_TEXT
from relowisa_shared.security.filters import FIELD_ORDER, FIELDS
from relowisa_shared.security.imports_catalog import KIND_KEYS
from relowisa_shared.security.policy import PLANT_COOKIE
from relowisa_shared.security.screens import screen_keys, screen_label, screens
from relowisa_shared.timekeeping import dates
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import fix_text, form, form_list, query, to_int
from relowisa_shared.web.responses import go

from ..services.admin_service import LINK_KINDS, SETTINGS, AdminError, departments_text, families_text

SIMULATE_COOKIE = "relowisa-simulate"
guard = guarded("Administration error")


class AdminRoutes:

    def __init__(self, admin, views, policies):
        self.admin = admin
        self.views = views
        self.policies = policies

    def page(self, name, tab, **values):
        return self.views.render(name, tabs=ADMIN_TABS, tab=tab, **values)

    def register(self, app):
        app.route("/admin", "GET", guard(self.overview))
        app.route("/admin/plants", "GET", guard(self.plants))
        app.route("/admin/plants", "POST", guard(self.plants_save))
        app.route("/admin/groups", "GET", guard(self.groups))
        app.route("/admin/groups", "POST", guard(self.group_new))
        app.route("/admin/groups/link", "POST", guard(self.group_link))
        app.route("/admin/groups/<gid:int>", "GET", guard(self.group))
        app.route("/admin/groups/<gid:int>", "POST", guard(self.group_save))
        app.route("/admin/screens", "GET", guard(self.screens))
        app.route("/admin/screens", "POST", guard(self.screens_save))
        app.route("/admin/imports", "GET", guard(self.imports))
        app.route("/admin/imports", "POST", guard(self.imports_save))
        app.route("/admin/filters", "GET", guard(self.filters))
        app.route("/admin/filters", "POST", guard(self.filters_save))
        app.route("/admin/links", "GET", guard(self.links))
        app.route("/admin/links", "POST", guard(self.links_save))
        app.route("/admin/settings", "GET", guard(self.settings))
        app.route("/admin/settings", "POST", guard(self.settings_save))
        app.route("/admin/simulate", "GET", guard(self.simulate))
        app.route("/admin/simulate", "POST", guard(self.simulate_start))
        app.route("/admin/simulate/stop", ["GET", "POST"], self.simulate_stop)
        app.route("/plant", "GET", self.choose_plant)

    def overview(self):
        return self.page("admin_overview", "overview", sign_in_mode=context.require().runtime.auth_mode(),
                         **self.admin.overview())

    def plants(self):
        return self.page("admin_plants", "plants", **self.admin.plants())

    def plants_save(self):
        action = form("action")
        self.admin.save_plant(action, to_int(form("id")), form("code").upper(), form("name"), bool(form("active")))
        go("/admin/plants", "admin_deleted" if action == "delete" else "admin_saved")

    def groups(self):
        return self.page("admin_groups", "groups", **self.admin.groups())

    @staticmethod
    def group_values():
        return {"name": form("name").strip(), "description": form("description"), "entra_id": form("entra_id") or None,
                "operator": 1 if form("operator") else 0, "families": families_text(form_list("family")),
                "departments": departments_text(form_list("department")),
                "all_families": 1 if form("all_families") else 0,
                "superadmin": 1 if form("superadmin") else 0, "active": 1 if form("active") else 0}

    def group_new(self):
        gid = self.admin.create_group(self.group_values())
        go(f"/admin/groups/{gid}", "admin_saved")

    def group_link(self):
        self.admin.link_code(form("code"), to_int(form("group")))
        go("/admin/groups", "admin_saved")

    def group(self, gid):
        return self.page("admin_group", "groups", **self.admin.group(gid))

    def group_save(self, gid):
        action = form("action")
        plant_ids = {to_int(v) for v in form_list("plant")}
        levels = {key: form("level:" + key) for key in screen_keys()}
        self.admin.save_group(gid, action, self.group_values(), plant_ids, levels)
        if action == "delete":
            go("/admin/groups", "admin_deleted")
        go(f"/admin/groups/{gid}", "admin_saved")

    def screens(self):
        return self.page("admin_screens", "screens", **self.admin.screens_page())

    def screens_save(self):
        policy = self.policies.current()
        chosen = {}
        for g in policy.groups.values():
            subject = "g:%d" % g["id"]
            for key in screen_keys():
                value = form("%s|%s" % (subject, key), None)
                if value is not None:
                    chosen[(subject, key)] = value
        self.admin.save_screens(chosen)
        go("/admin/screens", "admin_saved")

    def imports(self):
        return self.page("admin_imports", "imports", **self.admin.imports_page())

    def imports_save(self):
        if form("action") == "reset":
            self.admin.reset_imports()
            go("/admin/imports", "admin_saved")
        self.admin.save_imports({kind: form_list(kind) for kind in KIND_KEYS})
        go("/admin/imports", "admin_saved")

    def filters(self):
        data = self.admin.filters_page(to_int(query("edit")), query("field"))
        return self.page("admin_filters", "filters", fields=FIELDS, field_order=FIELD_ORDER, screens=screens(),
                         screen_label=screen_label, **data)

    def filters_save(self):
        action = form("action")
        values = sorted({v for v in form_list("values") if v})
        extra = [v.strip() for v in form("extra").replace(";", ",").split(",") if v.strip()]
        self.admin.save_filter(action, to_int(form("id")), form("field"), form("screen"), form("subject"),
                               sorted(set(values) | set(extra)), bool(form("hidden")))
        go("/admin/filters", "admin_deleted" if action == "delete" else "admin_saved")

    def links(self):
        kind = query("kind") if query("kind") in LINK_KINDS else "materials"
        filters = {"q": query("q"), "family": query("family"), "plant": query("plant")}
        data = self.admin.links_page(kind, filters)
        return self.page("admin_links", "links", kind=kind, kinds={k: (label,) for k, label in LINK_KINDS.items()},
                         filters=filters, back=request.query_string, **data)

    def links_save(self):
        kind = form("kind")
        back = form("back")
        payload = {"plant_id": to_int(form("plant_id")), "scope": form("scope"),
                   "ids": [to_int(v) for v in form_list("ids") if v.isdigit()],
                   "with_materials": bool(form("with_materials"))}
        if payload["scope"] == "filtered":
            found = parse_qs(back)
            payload["filters"] = {key: fix_text((found.get(key) or [""])[0]).strip() for key in ("q", "family", "plant")}
        self.admin.assign_links(kind, payload)
        go("/admin/links" + ("?" + back if back else ""), "admin_linked")

    def settings(self):
        actor = context.actor()
        data = self.admin.settings_page(actor.today(),
                                        lambda key: dates.placeholder(actor.language, False, key))
        return self.page("admin_settings", "settings", config_footer=FOOTER_TEXT, **data)

    def settings_save(self):
        values = {}
        for key, _, kind, _ in SETTINGS:
            if kind in ("check", "check_on"):
                values[key] = "1" if form(key) else "0"
            elif kind == "number":
                values[key] = str(to_int(form(key))) if to_int(form(key)) > 0 else ""
            else:
                raw = request.forms.get(key)
                values[key] = (raw.encode("latin-1").decode("utf-8") if raw else "").strip()
        policy = self.policies.current()
        zones = {pid: form(f"tz_{pid}") for pid in policy.plants}
        actor = context.actor()
        self.admin.save_settings(values, form("date_format"), zones,
                                 lambda zone: actor.t("Unknown time zone: {a}", a=zone))
        go("/admin/settings", "admin_saved")

    def simulate(self):
        return self.page("admin_simulate", "simulate", **self.admin.simulate_page())

    def simulate_start(self):
        target = form("target")
        if not target.startswith("g:"):
            raise AdminError("Choose a group.")
        response.set_cookie(SIMULATE_COOKIE, target, path="/", httponly=True, samesite="lax")
        redirect("/")

    def simulate_stop(self):
        response.delete_cookie(SIMULATE_COOKIE, path="/")
        redirect("/admin/simulate" if context.real_user().admin else "/")

    def choose_plant(self):
        value = query("id")
        target = query("next") or "/"
        if not target.startswith("/") or target.startswith("//"):
            target = "/"
        if value == "all" or (value.isdigit() and int(value) in self.policies.current().plants):
            response.set_cookie(PLANT_COOKIE, value, path="/", max_age=365 * 24 * 3600, samesite="lax")
        redirect(target)

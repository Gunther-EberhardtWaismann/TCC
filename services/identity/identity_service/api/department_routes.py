import re

from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list, to_int
from relowisa_shared.web.responses import go

from ..services.department_service import DepartmentError

guard = guarded("Department error")
SEPARATORS = re.compile(r"[\s,;]+")


def department_values():
    return {"code": form("code"), "name": form("name"), "plant_id": to_int(form("plant_id")),
            "active": bool(form("active"))}


def family_values():
    return {"name": form("name"), "department_id": to_int(form("department_id")),
            "sort_order": to_int(form("sort_order")), "active": bool(form("active"))}


def controller_pairs(action):
    department_id = to_int(form("department_id"))
    if action == "release":
        return [(form("code"), None)]
    if action == "move":
        return [(form("code"), department_id)]
    if action == "bulk":
        return [(code, department_id) for code in form_list("pick")]
    return [(code, department_id) for code in SEPARATORS.split(form("codes")) if code]


class DepartmentRoutes:

    def __init__(self, departments, views):
        self.departments = departments
        self.views = views

    def register(self, app):
        app.route("/admin/departments", "GET", guard(self.admin_page))
        app.route("/admin/departments", "POST", guard(self.save_department))
        app.route("/admin/departments/families", "POST", guard(self.save_family))
        app.route("/admin/departments/controllers", "POST", guard(self.save_controllers))
        app.route("/departments", "GET", guard(self.tree))
        app.route("/departments/families", "POST", guard(self.manage_family))

    def admin_page(self):
        return self.views.render("admin_departments", tabs=ADMIN_TABS, tab="departments", **self.departments.page())

    def save_department(self):
        action = form("action")
        self.departments.save_department(action, to_int(form("id")), department_values())
        go("/admin/departments", "department_deleted" if action == "delete" else "department_saved")

    def save_family(self):
        action = form("action")
        self.departments.save_family(action, form("code").upper(), family_values(), context.user())
        go("/admin/departments#families", "family_deleted" if action == "delete" else "family_saved")

    def save_controllers(self):
        self.departments.save_controllers(controller_pairs(form("action")))
        go("/admin/departments#controllers", "controllers_saved")

    def tree(self):
        ctx = context.require()
        data = self.departments.tree(ctx.departments)
        return self.views.render("departments", **data)

    def manage_family(self):
        action = form("action")
        if action not in ("add", "save"):
            raise DepartmentError("Only the administrators delete families: deactivate it instead.")
        self.departments.save_family(action, form("code").upper(), family_values(), context.user())
        go("/departments", "family_saved")

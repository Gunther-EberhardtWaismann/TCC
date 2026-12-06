from types import MappingProxyType

from relowisa_shared.platform import ADMIN_TABS
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, form_list
from relowisa_shared.web.responses import go

from ..domain import controller_switches

PAGES = MappingProxyType({
    controller_switches.BOXES: {
        "path": "/admin/schedule-boxes", "tab": "schedule_boxes", "heading": "Virtual boxes by MRP controller",
        "intro": "Tick the MRP controllers that use the Virtual boxes and Box receiving tabs of the Schedule. For the "
                 "other controllers the tabs are hidden and no box is created, cancelled or received."},
    controller_switches.TYPE_COLUMN: {
        "path": "/admin/schedule-type", "tab": "schedule_type", "heading": "Type column by MRP controller",
        "intro": "Tick the MRP controllers that show the Type column (assembly or export) on the Schedule. For the "
                 "other controllers the column is hidden on the screen, in the print and in the CSV."},
})


class ScheduleSwitchRoutes:

    def __init__(self, switches, views):
        self.switches = switches
        self.views = views

    def register(self, app):
        guard = guarded("Administration error")
        app.route(PAGES[controller_switches.BOXES]["path"], "GET", guard(self.boxes_page))
        app.route(PAGES[controller_switches.BOXES]["path"], "POST", guard(self.boxes_save))
        app.route(PAGES[controller_switches.TYPE_COLUMN]["path"], "GET", guard(self.type_page))
        app.route(PAGES[controller_switches.TYPE_COLUMN]["path"], "POST", guard(self.type_save))

    def page(self, kind):
        info = PAGES[kind]
        return self.views.render("admin_schedule_switch", tabs=ADMIN_TABS, tab=info["tab"], heading=info["heading"],
                                 intro=info["intro"], path=info["path"], **self.switches.page(kind))

    def save(self, kind):
        self.switches.save(kind, form_list("controller") + controller_switches.typed(form("extra")))
        go(PAGES[kind]["path"], "admin_saved")

    def boxes_page(self):
        return self.page(controller_switches.BOXES)

    def boxes_save(self):
        self.save(controller_switches.BOXES)

    def type_page(self):
        return self.page(controller_switches.TYPE_COLUMN)

    def type_save(self):
        self.save(controller_switches.TYPE_COLUMN)

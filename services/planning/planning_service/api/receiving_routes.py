from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import as_json

from ..domain import box_states, controller_switches, line_notes, schedule_lines
from .department_guard import allowed_controllers
from .json_replies import body, refusing


class ReceivingRoutes:

    def __init__(self, receiving, views, switches):
        self.receiving = receiving
        self.views = views
        self.switches = switches

    def register(self, app):
        app.route("/schedule/receiving", "GET", self.page)
        app.route("/schedule/receiving/confirm", "POST", self.confirm)
        app.route("/schedule/receiving/<box_id:int>/undo", "POST", self.undo)

    @guarded("Box receiving error")
    def page(self):
        controller = query("mrp").upper()
        status = box_states.status_choice(query("status"), box_states.OPEN)
        return self.views.render("schedule_receiving", controller=controller, status=status,
                                 statuses=box_states.LISTS, status_labels=box_states.LABELS,
                                 type_labels=schedule_lines.TYPE_LABELS, reasons=line_notes.REASONS,
                                 **self.receiving.page(controller, status, self.switches.chosen(controller_switches.BOXES),
                                                       allowed_controllers()))

    @refusing
    def confirm(self):
        data = body()
        ids = data.get("ids") if isinstance(data.get("ids"), list) else []
        done = self.receiving.confirm(ids, data.get("note"), context.actor().now(),
                                      self.switches.chosen(controller_switches.BOXES), allowed_controllers())
        return as_json(dict(done, ok=True))

    @refusing
    def undo(self, box_id):
        self.switches.require_box(box_id)
        self.receiving.undo(box_id, allowed_controllers())
        return as_json({"ok": True})

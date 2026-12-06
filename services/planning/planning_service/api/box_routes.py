from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import as_json, fail

from ..domain import box_states, code128, controller_switches, line_notes, schedule_lines
from .department_guard import allowed_controllers, mine, only_mine, require_controller
from .json_replies import body, listed, refusing


class BoxRoutes:

    def __init__(self, boxes, schedule, views, switches):
        self.boxes = boxes
        self.schedule = schedule
        self.views = views
        self.switches = switches

    def register(self, app):
        app.route("/schedule/boxes", "GET", self.page)
        app.route("/schedule/boxes", "POST", self.create)
        app.route("/schedule/boxes/<box_id:int>/cancel", "POST", self.cancel)
        app.route("/schedule/boxes/<box_id:int>/label", "GET", self.label)

    @guarded("Virtual boxes error")
    def page(self):
        controller = query("mrp").upper()
        status = box_states.status_choice(query("status"), box_states.OPEN)
        fresh = {int(v) for v in query("new").split(",") if v.strip().isdigit()}
        chosen = self.switches.chosen(controller_switches.BOXES)
        released = controller_switches.allows(chosen, controller)
        data = self.boxes.page(controller if released else "", context.actor().today(), status)
        controllers = only_mine(c for c in self.schedule.controllers() if controller_switches.allows(chosen, c))
        return self.views.render("schedule_boxes", controller=controller, status=status, fresh=fresh,
                                 released=released, controllers=controllers, statuses=box_states.LISTS,
                                 status_labels=box_states.LABELS, type_labels=schedule_lines.TYPE_LABELS,
                                 reasons=line_notes.REASONS, **data)

    def require_box(self, box_id):
        self.switches.require_box(box_id)
        box = self.boxes.label(box_id)
        if box is not None:
            require_controller(box["controller"])

    @refusing
    def create(self):
        data = body()
        self.switches.require(data.get("mrp"))
        require_controller(data.get("mrp"))
        created = self.boxes.create(str(data.get("mrp") or ""), listed(data.get("materials")), context.actor().now(),
                                    bool(data.get("mix")), data.get("per_box"))
        print(f"{len(created)} virtual boxes created")
        return as_json({"ok": True, "boxes": created})

    @refusing
    def cancel(self, box_id):
        self.require_box(box_id)
        self.boxes.cancel(box_id, context.actor().now())
        return as_json({"ok": True})

    @guarded("Box label error")
    def label(self, box_id):
        box = self.boxes.label(box_id)
        if box is None:
            fail("Box not found.")
        if not self.switches.boxes_allowed(box["controller"]):
            fail(f"The virtual boxes are not released for the MRP controller {box['controller']}.")
        if not mine(box["controller"], allowed_controllers()):
            fail(f"The MRP controller {box['controller']} belongs to another department.")
        return self.views.render("box_label", box=box, type_labels=schedule_lines.TYPE_LABELS,
                                 barcode=code128.bars(box["serial"]))

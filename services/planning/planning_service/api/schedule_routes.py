from datetime import datetime

from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import query, to_int
from relowisa_shared.web.responses import as_json

from ..domain import line_notes, schedule_lines
from .department_guard import allowed_controllers, mine, only_mine
from .json_replies import body


class ScheduleRoutes:

    def __init__(self, schedule, notes, views, switches):
        self.schedule = schedule
        self.notes = notes
        self.views = views
        self.switches = switches

    def register(self, app):
        app.route("/schedule", "GET", self.page)
        app.route("/schedule/done", "POST", self.done)

    def done(self):
        actor = context.actor()
        data = body()
        controller = str(data.get("mrp") or "").strip().upper()
        material, day, kind = str(data.get("material") or "").strip(), str(data.get("date") or ""), str(data.get("type") or "")
        produced = 0
        try:
            datetime.strptime(day, "%Y-%m-%d")
            produced = schedule_lines.parse_produced(data)
        except (TypeError, ValueError):
            controller = ""
        if not controller or not material or kind not in schedule_lines.TYPE_LABELS:
            return as_json({"error": actor.t("Invalid line.")}, 400)
        if not mine(controller, allowed_controllers()):
            return as_json({"error": actor.t("This line belongs to another department.")}, 403)
        at = self.schedule.set_produced((controller, material, day, kind), produced, actor.now())
        return as_json({"ok": True, "at": at if produced else "", "produced": produced})

    @guarded("Schedule error")
    def page(self):
        actor = context.actor()
        controller = query("mrp").upper()
        values = self.schedule.values()
        horizon = schedule_lines.horizon_choice(to_int(query("horizon"), schedule_lines.default_horizon(values)),
                                                values)
        today = actor.today()
        data = self.schedule.build(controller, today, horizon) if controller else None
        counts = self.notes.counts([r["material"] for r in data["rows"]]) if data else {}
        return self.views.render("schedule", controller=controller, horizon=horizon,
                                 horizons=schedule_lines.horizons_of(values),
                                 controllers=only_mine(self.schedule.controllers()),
                                 data=data, type_labels=schedule_lines.TYPE_LABELS,
                                 TYPE_ASSEMBLY=schedule_lines.TYPE_ASSEMBLY,
                                 assembly_elements=schedule_lines.assembly_elements(values),
                                 export_elements=schedule_lines.export_elements(values),
                                 today=today.strftime("%Y-%m-%d"),
                                 note_counts=counts, note_key=line_notes.count_key, reasons=line_notes.REASONS,
                                 **self.switches.flags(controller))

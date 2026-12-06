from relowisa_shared.parameters import FIXED

from ..domain import controller_switches, schedule_lines
from ..repositories import boxes_repository, schedule_repository, settings_repository


class ScheduleSwitches:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    @staticmethod
    def read(conn, kind):
        return controller_switches.parse(settings_repository.get(conn, controller_switches.SETTING_KEYS[kind]))

    def chosen(self, kind):
        with self.database.reading() as conn:
            return self.read(conn, kind)

    def flags(self, controller):
        if not controller:
            return {"boxes_on": True, "type_on": True}
        with self.database.reading() as conn:
            boxes = self.read(conn, controller_switches.BOXES)
            columns = self.read(conn, controller_switches.TYPE_COLUMN)
        return {"boxes_on": controller_switches.allows(boxes, controller),
                "type_on": controller_switches.allows(columns, controller)}

    def boxes_allowed(self, controller):
        return controller_switches.allows(self.chosen(controller_switches.BOXES), controller)

    def require(self, controller):
        controller_switches.require(self.chosen(controller_switches.BOXES), controller)

    def require_box(self, box_id):
        with self.database.reading() as conn:
            chosen = self.read(conn, controller_switches.BOXES)
            box = boxes_repository.by_id(conn, box_id) if chosen is not None else None
        if box:
            controller_switches.require(chosen, box["controller"])

    def page(self, kind):
        with self.database.reading() as conn:
            chosen = self.read(conn, kind)
            with_demand = schedule_repository.controllers(conn, schedule_lines.upper_elements(self.parameters.current()))
            others = boxes_repository.controllers(conn) if kind == controller_switches.BOXES else []
        rows = controller_switches.rows(chosen, with_demand, others)
        return {"rows": rows, "saved": chosen is not None, "released": sum(1 for r in rows if r["on"])}

    def save(self, kind, values):
        with self.database.writing() as conn:
            settings_repository.put(conn, controller_switches.SETTING_KEYS[kind], controller_switches.dump(values))

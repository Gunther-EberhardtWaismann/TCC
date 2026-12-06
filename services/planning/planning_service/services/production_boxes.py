from relowisa_shared.parameters import FIXED

from ..domain import box_packing, box_quantities, box_states
from ..domain.errors import PlanningError
from ..repositories import box_serials_repository, boxes_repository
from . import box_listing


def requested_lines(item, material):
    merged = {}
    for raw in item.get("lines") or []:
        key = box_quantities.line_key(material, str(raw.get("date") or "")[:10], str(raw.get("type") or "").upper())
        try:
            quantity = int(raw.get("quantity"))
        except (TypeError, ValueError):
            raise PlanningError("Enter whole numbers of pieces.") from None
        if quantity < 0:
            raise PlanningError("Enter whole numbers of pieces.")
        merged[key] = merged.get(key, 0) + quantity
    return {key: quantity for key, quantity in merged.items() if quantity > 0}


class ProductionBoxes:

    def __init__(self, database, schedule, parameters=FIXED):
        self.database = database
        self.schedule = schedule
        self.parameters = parameters

    def lines(self, controller, today):
        rows = self.schedule.build(controller, today, 0)["rows"]
        with self.database.reading() as conn:
            boxed = boxes_repository.boxed(conn, controller)
        return box_quantities.boxable(rows, boxed)

    def page(self, controller, today, status):
        if not controller:
            return {"groups": [], "boxes": [], "counts": {}}
        groups = box_quantities.by_material(self.lines(controller, today))
        with self.database.reading() as conn:
            boxes = box_listing.listed(conn, controller, status, int(self.parameters.current()["schedule.recent_boxes"]))
            counts = boxes_repository.counts(conn, controller)
        return {"groups": groups, "boxes": boxes, "counts": counts}

    @staticmethod
    def chosen_lines(materials, lines):
        found = []
        for item in materials:
            material = str(item.get("material") or "").strip().upper()
            wanted = requested_lines(item, material)
            if not material or not wanted:
                continue
            chosen = []
            for key, quantity in wanted.items():
                line = lines.get(key)
                if not line:
                    raise PlanningError("A chosen line is no longer in the schedule. Reload the page.")
                chosen.append(dict(line, quantity=quantity))
            chosen.sort(key=lambda line: (line["date"], line["type"]))
            found.append((item, chosen))
        return found

    def plans(self, materials, lines, mix=False, per_box=None):
        found = self.chosen_lines(materials, lines)
        if mix:
            everything = [line for _item, chosen in found for line in chosen]
            total = sum(line["quantity"] for line in everything)
            groups = [(box_packing.mixed_per_box(per_box, total), everything)] if everything else []
        else:
            groups = [(box_packing.per_box_of(item.get("per_box")), chosen) for item, chosen in found]
        box_packing.check_size(sum(box_packing.box_count(sum(line["quantity"] for line in chosen), size)
                                   for size, chosen in groups), int(self.parameters.current()["schedule.box_batch"]))
        return groups

    @staticmethod
    def check_left(groups, boxed):
        for _per_box, chosen in groups:
            for line in chosen:
                if line["quantity"] > line["total"] - boxed.get(line["key"], 0):
                    raise PlanningError("A line has fewer pieces left to put in boxes than asked. Reload the page.")

    def create(self, controller, materials, now, mix=False, per_box=None):
        controller = (controller or "").strip().upper()
        if not controller:
            raise PlanningError("Enter the MRP controller.")
        lines = {line["key"]: line for line in self.lines(controller, now.date())}
        groups = self.plans(materials, lines, mix, per_box)
        packed = [box for size, chosen in groups for box in box_packing.pack(chosen, size)]
        at = now.strftime("%Y-%m-%d %H:%M")
        created = []
        with self.database.writing() as conn:
            numbers = box_serials_repository.reserve(conn, now.year, len(packed))
            self.check_left(groups, boxes_repository.boxed(conn, controller))
            for number, box in zip(numbers, packed):
                inside = box_packing.materials_of(box)
                values = {"serial": box_packing.serial_of(now.year, number), "controller": controller,
                          "material": ", ".join(material for material, _d in inside),
                          "description": inside[0][1] if len(inside) == 1 else "",
                          "quantity": sum(line["quantity"] for line in box), "at": at}
                box_id = boxes_repository.add_box(conn, values)
                boxes_repository.add_items(conn, box_id, box)
                created.append({"id": box_id, "serial": values["serial"], "material": values["material"],
                                "quantity": values["quantity"]})
        return created

    def cancel(self, box_id, now):
        with self.database.writing() as conn:
            box = boxes_repository.by_id(conn, box_id)
            if not box:
                raise PlanningError("Box not found.")
            box_states.can_cancel(box)
            boxes_repository.cancel(conn, box_id, now.strftime("%Y-%m-%d %H:%M"))

    def label(self, box_id):
        with self.database.reading() as conn:
            return box_listing.one(conn, box_id)

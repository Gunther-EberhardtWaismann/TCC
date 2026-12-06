from relowisa_shared.parameters import DEFAULTS, FIXED

from ..domain import box_states, controller_switches, note_rules
from ..domain.errors import PlanningError
from ..repositories import box_notes_repository, boxes_repository
from . import box_listing


def chosen_ids(values, most=DEFAULTS["schedule.receive_at_once"]):
    ids = []
    for value in values or []:
        try:
            number = int(value)
        except (TypeError, ValueError):
            continue
        if number > 0 and number not in ids:
            ids.append(number)
    if not ids:
        raise PlanningError("Choose at least one box.")
    if len(ids) > most:
        raise PlanningError(f"At most {most} boxes at a time.")
    return ids


def require_department(box, allowed):
    if allowed is not None and str(box["controller"] or "").strip().upper() not in allowed:
        raise PlanningError(f"The MRP controller {box['controller']} belongs to another department.")


class BoxReceiving:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def page(self, controller, status, chosen=None, allowed=None):
        released = (not controller or controller_switches.allows(chosen, controller)) and (
            allowed is None or not controller or controller.upper() in allowed)
        among = controller_switches.among(chosen, controller)
        if allowed is not None and not controller:
            among = sorted(allowed if among is None else set(among) & allowed)
        with self.database.reading() as conn:
            controllers = [c for c in boxes_repository.controllers(conn) if controller_switches.allows(chosen, c)
                           and (allowed is None or str(c).upper() in allowed)]
            if not released:
                return {"boxes": [], "controllers": controllers, "counts": {}, "released": False}
            listed = int(self.parameters.current()["schedule.receiving_rows"])
            return {"boxes": box_listing.listed(conn, controller, status, listed, among), "controllers": controllers,
                    "counts": boxes_repository.counts(conn, controller, among), "released": True}

    def confirm(self, values, note, now, chosen=None, allowed=None):
        values_now = self.parameters.current()
        ids = chosen_ids(values, int(values_now["schedule.receive_at_once"]))
        body = note_rules.clean_text(note, int(values_now["schedule.note_length"])) if str(note or "").strip() else ""
        at = now.strftime("%Y-%m-%d %H:%M")
        received, skipped = [], []
        with self.database.writing() as conn:
            boxes = boxes_repository.by_ids(conn, ids)
            for box in boxes:
                controller_switches.require(chosen, box["controller"])
                require_department(box, allowed)
            for box in boxes:
                if box_states.can_receive(box) and boxes_repository.receive(conn, box["id"], at):
                    received.append(box["id"])
                    if body:
                        box_notes_repository.add(conn, box["id"], body, at)
                else:
                    skipped.append(box["serial"])
        return {"received": received, "skipped": skipped, "at": at}

    def undo(self, box_id, allowed=None):
        with self.database.writing() as conn:
            box = boxes_repository.by_id(conn, box_id)
            if not box:
                raise PlanningError("Box not found.")
            require_department(box, allowed)
            box_states.can_undo(box)
            boxes_repository.undo_receipt(conn, box_id)

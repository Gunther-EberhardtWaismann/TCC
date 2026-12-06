from types import MappingProxyType

from .errors import PlanningError

OPEN = "open"
RECEIVED = "received"
CANCELLED = "cancelled"
LABELS = MappingProxyType({OPEN: "Waiting for receipt", RECEIVED: "Received", CANCELLED: "Cancelled"})
TONES = MappingProxyType({OPEN: "warning", RECEIVED: "positive", CANCELLED: "neutral"})
LISTS = ("open", "received", "cancelled", "all")


def status_choice(value, default=OPEN):
    return value if value in LISTS else default


def can_cancel(box):
    if box["status"] != OPEN:
        raise PlanningError("Only a box waiting for receipt can be cancelled.")


def can_receive(box):
    return box["status"] == OPEN


def can_undo(box):
    if box["status"] != RECEIVED:
        raise PlanningError("This box has not been received.")

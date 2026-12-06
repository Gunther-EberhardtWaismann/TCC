from datetime import datetime

from . import note_rules
from .errors import PlanningError
from .schedule_lines import TYPE_LABELS

REASONS = (
    ("raw_material", "Missing raw material"),
    ("machine", "Machine stopped or in maintenance"),
    ("tooling", "Tool or device"),
    ("quality", "Quality"),
    ("people", "Staff"),
    ("priority", "Priority changed"),
    ("other", "Other"),
)
REASON_KEYS = frozenset(key for key, _label in REASONS)


def clean_reason(value):
    reason = str(value or "").strip()
    return reason if reason in REASON_KEYS else ""


def clean_line(data):
    material = str(data.get("material") or "").strip().upper()
    day = str(data.get("date") or "").strip()[:10]
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        material = ""
    if not material or len(material) > 40:
        raise PlanningError("Invalid line.")
    kind = str(data.get("type") or "").strip().upper()
    return {"material": material, "date": day, "type": kind if kind in TYPE_LABELS else "",
            "controller": str(data.get("mrp") or "").strip().upper()[:20]}


def shown(note):
    return dict(note_rules.shown(note), reason=note["reason"], type=note["line_type"])


def count_key(material, day):
    return "%s|%s" % (material, day)

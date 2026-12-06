from relowisa_shared.parameters import DEFAULTS

from .errors import PlanningError


def clean_text(value, longest=DEFAULTS["schedule.note_length"]):
    text = str(value or "").strip()
    if not text:
        raise PlanningError("Write the note.")
    if len(text) > longest:
        raise PlanningError(f"A note holds at most {longest} characters.")
    return text


def check_change(note):
    if not note:
        raise PlanningError("Note not found.")
    return note


def shown(note):
    return {"id": note["id"], "text": note["body"], "at": note["created_at"], "edited": note["updated_at"] or "",
            "editable": True}

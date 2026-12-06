from relowisa_shared.parameters import FIXED

from ..domain import line_notes, note_rules
from ..domain.errors import PlanningError
from ..repositories import line_notes_repository
from .department_imports import material_department


def check_line(conn, view, material):
    if view is not None and view.limited and material_department(conn, view.policy, material) not in view.ids:
        raise PlanningError("This line belongs to another department.")


class LineNotes:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def longest(self):
        return int(self.parameters.current()["schedule.note_length"])

    def of_line(self, data, view=None):
        line = line_notes.clean_line(data)
        with self.database.reading() as conn:
            check_line(conn, view, line["material"])
            notes = line_notes_repository.of_line(conn, line["material"], line["date"])
        return [line_notes.shown(note) for note in notes]

    def counts(self, materials):
        if not materials:
            return {}
        with self.database.reading() as conn:
            found = line_notes_repository.counts(conn, materials)
        return {line_notes.count_key(material, day): total for (material, day), total in found.items()}

    def add(self, data, at, view=None):
        line = line_notes.clean_line(data)
        reason, body = line_notes.clean_reason(data.get("reason")), note_rules.clean_text(data.get("text"), self.longest())
        with self.database.writing() as conn:
            check_line(conn, view, line["material"])
            note_id = line_notes_repository.add(conn, line, reason, body, at)
            note = line_notes_repository.by_id(conn, note_id)
            total = line_notes_repository.count_of(conn, line["material"], line["date"])
        return line_notes.shown(note), total

    def change(self, note_id, data, at, view=None):
        reason, body = line_notes.clean_reason(data.get("reason")), note_rules.clean_text(data.get("text"), self.longest())
        with self.database.writing() as conn:
            note = note_rules.check_change(line_notes_repository.by_id(conn, note_id))
            check_line(conn, view, note["material"])
            line_notes_repository.change(conn, note_id, reason, body, at)
            note = line_notes_repository.by_id(conn, note_id)
        return line_notes.shown(note)

    def delete(self, note_id, view=None):
        with self.database.writing() as conn:
            note = note_rules.check_change(line_notes_repository.by_id(conn, note_id))
            check_line(conn, view, note["material"])
            line_notes_repository.delete(conn, note_id)
            return line_notes_repository.count_of(conn, note["material"], note["need_date"])

from ..domain import line_notes, note_rules
from ..domain.errors import PlanningError
from ..repositories import box_notes_repository, boxes_repository, line_notes_repository


class BoxNotes:

    def __init__(self, database):
        self.database = database

    def of_box(self, box_id):
        with self.database.reading() as conn:
            if not boxes_repository.by_id(conn, box_id):
                raise PlanningError("Box not found.")
            lines = boxes_repository.lines_of(conn, [box_id]).get(box_id, [])
            from_lines = line_notes_repository.of_lines(conn, {(line["material"], line["date"]) for line in lines})
            own = box_notes_repository.of_box(conn, box_id)
        return ([dict(line_notes.shown(note), editable=False, material=note["material"], date=note["need_date"])
                 for note in from_lines] + [dict(note_rules.shown(note), editable=False, box=True) for note in own])

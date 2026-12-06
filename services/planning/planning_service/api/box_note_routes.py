from relowisa_shared.web.responses import as_json

from ..presenters.box_rows import note_rows
from .json_replies import refusing


class BoxNoteRoutes:

    def __init__(self, notes, prefix):
        self.notes = notes
        self.prefix = prefix

    def register(self, app):
        app.route(self.prefix + "/<box_id:int>/notes", "GET", self.listing)

    @refusing
    def listing(self, box_id):
        return as_json({"notes": note_rows(self.notes.of_box(box_id))})

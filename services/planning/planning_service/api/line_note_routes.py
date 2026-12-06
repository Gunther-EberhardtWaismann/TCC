from relowisa_shared.web import context
from relowisa_shared.web.forms import query
from relowisa_shared.web.responses import as_json

from .acting import minute
from .json_replies import body, refusing


def view():
    return context.require().departments


class LineNoteRoutes:

    def __init__(self, notes):
        self.notes = notes

    def register(self, app):
        app.route("/schedule/notes", "GET", self.listing)
        app.route("/schedule/notes", "POST", self.add)
        app.route("/schedule/notes/<note_id:int>", "POST", self.change)
        app.route("/schedule/notes/<note_id:int>/delete", "POST", self.delete)

    @refusing
    def listing(self):
        line = {"material": query("material"), "date": query("date")}
        return as_json({"notes": self.notes.of_line(line, view())})

    @refusing
    def add(self):
        note, total = self.notes.add(body(), minute(), view())
        return as_json({"ok": True, "note": note, "count": total})

    @refusing
    def change(self, note_id):
        return as_json({"ok": True, "note": self.notes.change(note_id, body(), minute(), view())})

    @refusing
    def delete(self, note_id):
        return as_json({"ok": True, "count": self.notes.delete(note_id, view())})

from relowisa_shared.web.forms import to_int

from ..domain import oee_sheet
from ..domain.errors import ProductionError
from ..repositories import machines_repository, oee_settings_repository


class OeeSettings:

    def __init__(self, database):
        self.database = database

    def page(self, machine_id):
        with self.database.reading() as conn:
            machines = machines_repository.codes_list(conn)
            own = oee_settings_repository.has_own_layout(conn, machine_id)
            layout = oee_settings_repository.layout(conn, machine_id)
            reason_rows = oee_settings_repository.all_reasons(conn)
        texts = {s: oee_sheet.layout_text(layout.get(s, [])) for s in oee_sheet.SHIFT_ORDER}
        return {"machines": machines, "machine_id": machine_id, "own": own, "texts": texts, "reason_rows": reason_rows}

    def act(self, action, machine_id, get):
        slots = None
        if action == "save_layout":
            slots = {shift: oee_sheet.parse_layout(get(f"layout_{shift}")) for shift in oee_sheet.SHIFT_ORDER}
            if not any(slots.values()):
                raise ProductionError("Define at least one slot")
        with self.database.writing() as conn:
            if action == "add_reason":
                category, name = get("category"), get("name")
                if category in oee_sheet.CATEGORY_FIELD and name:
                    oee_settings_repository.add_reason(conn, category, name)
            elif action == "toggle_reason":
                oee_settings_repository.toggle_reason(conn, to_int(get("id")))
            elif action == "delete_reason":
                oee_settings_repository.delete_reason(conn, to_int(get("id")))
            elif action == "save_layout":
                oee_settings_repository.replace_layout(conn, machine_id, slots)
            elif action == "reset_layout" and machine_id:
                oee_settings_repository.reset_layout(conn, machine_id)

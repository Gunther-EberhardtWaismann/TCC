import traceback

from relowisa_shared import families

from ..domain import master_rules
from ..readers import material_sheet
from ..repositories import machines_repository, materials_repository


class MaterialImport:

    def __init__(self, database, journal):
        self.database = database
        self.journal = journal

    def preview(self, frame):
        with self.database.reading() as conn:
            existing = materials_repository.code_set(conn)
            machines = machines_repository.code_set(conn)
        return {"rows": material_sheet.read_rows(frame, existing, machines)}

    @staticmethod
    def machine_link(item, machines, view, line):
        machine_code = str(item.get("machine_code", "")).strip()
        if not machine_code:
            return 0, 0, None, None
        machine = machines.get(machine_code)
        if machine is None:
            return 0, 0, None, f"Line {line}: machine '{machine_code}' not found"
        if not view.can_edit_machine(machine["id"]):
            return 0, 0, f"Line {line}: machine '{machine_code}' belongs to another department or family", None
        return machine["id"], machine["loop_num"], None, None

    def save_item(self, conn, item, line, context):
        machines, view = context
        policy = view.policy
        code = str(item.get("material", "")).strip().upper()
        if not code:
            return False, [f"Line {line}: material code is required"], []
        data, warnings = master_rules.import_values(item, line, policy.families)
        if not view.can_edit(data["family"], policy.department_of(data["family"], data["mrp_controller"])):
            return False, [f"Line {line}: material of another department or family"], []
        exists = materials_repository.exists(conn, code)
        if exists:
            family, controller = materials_repository.family_and_controller(conn, code)
            if not view.can_edit(families.normalize(family), policy.department_of(family, controller)):
                return False, [f"Line {line}: material {code} belongs to another department or family"], []
        machine_id, loop_num, error, warning = self.machine_link(item, machines, view, line)
        if error:
            return False, [error], []
        if warning:
            warnings.append(warning)
        data.update(machine_id=machine_id, loop_num=loop_num)
        if exists:
            materials_repository.update_by_code(conn, code, data)
            warnings.append(f"Line {line}: material {code} updated")
        else:
            materials_repository.insert(conn, dict(data, material=code))
        return True, [], warnings

    def save(self, items, view, stamp):
        with self.database.reading() as conn:
            machines = {m["code"]: m for m in machines_repository.choices(conn)}
        imported, errors, warnings = 0, [], []
        for index, item in enumerate(items):
            line = item.get("line") or index + 2
            try:
                with self.database.writing() as conn:
                    ok, item_errors, item_warnings = self.save_item(conn, item, line, (machines, view))
            except Exception as exc:
                traceback.print_exc()
                ok, item_errors, item_warnings = False, [f"Line {line}: unexpected error - {str(exc)[:100]}"], []
            imported += 1 if ok else 0
            errors += item_errors
            warnings += item_warnings
        self.journal.record("material_attributes", "", imported, "ok" if imported else "error",
                            f"{imported} imported, {len(errors)} errors, {len(warnings)} warnings", stamp)
        return {"success": bool(imported), "message": master_rules.import_message(imported, errors, warnings),
                "stats": {"imported": imported, "errors": len(errors), "warnings": len(warnings)},
                "error_details": errors[:10], "warning_details": warnings[:10]}

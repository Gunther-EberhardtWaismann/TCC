from relowisa_shared import families
from relowisa_shared.parameters import FIXED

from ..domain import demand_rules
from ..repositories import (
    bom_repository,
    cycle_times_repository,
    machines_repository,
    materials_repository,
    requirements_repository,
)


class CycleTimes:

    def __init__(self, database, journal, parameters=FIXED):
        self.database = database
        self.journal = journal
        self.parameters = parameters

    def material_ready(self, conn, code, view, context):
        sources, descriptions, words, invalid, number = context
        if code in sources:
            family, controller = sources[code]
            if not view.can_edit(family, view.material_department(family, controller)):
                invalid.append(f"{code}: material of another department")
                return None
            return "found"
        text = descriptions.get(code, "")
        family = demand_rules.guess_family(text, words)
        family = family if family in view.policy.families else ""
        controller = requirements_repository.controller_of_material(conn, code) or ""
        if not view.can_edit(family or None, view.material_department(family, controller)):
            invalid.append(f"{code}: new material of another department")
            return None
        materials_repository.insert_new(conn, code, text, family, number, controller)
        sources[code] = (families.normalize(family), controller)
        return "created"

    def save(self, values, invalid, view, file_name, stamp, per_machine=None):
        per_machine = per_machine or {}
        if not values and not per_machine:
            return {"success": False, "message": "No valid Material / TC row found.", "details": invalid[:10]}
        updated = created = saved = 0
        words = demand_rules.family_words(self.parameters.current())
        with self.database.writing() as conn:
            sources = {code: (families.normalize(family), controller)
                       for code, family, controller in materials_repository.department_sources(conn)}
            descriptions = bom_repository.descriptions(conn)
            for code, number in values.items():
                state = self.material_ready(conn, code, view, (sources, descriptions, words, invalid, number))
                if state == "found":
                    materials_repository.set_cycle_time(conn, code, number)
                    updated += 1
                elif state == "created":
                    created += 1
            machine_ids = {str(code).strip().upper(): machine_id
                           for machine_id, code in machines_repository.codes(conn).items() if code}
            for (code, mae), number in sorted(per_machine.items()):
                machine_id = machine_ids.get(mae)
                if machine_id is None:
                    invalid.append(f"{code}: MAE {mae} not found")
                    continue
                if not view.can_edit_machine(machine_id):
                    invalid.append(f"{code}: MAE {mae} of another department")
                    continue
                state = self.material_ready(conn, code, view, (sources, descriptions, words, invalid, 0.0))
                if state is None:
                    continue
                created += state == "created"
                cycle_times_repository.set_one(conn, code, machine_id, number)
                saved += 1
        self.journal.record("cycle_times", file_name, updated + created + saved, "ok",
                            f"{updated} updated, {saved} per MAE, {created} created", stamp)
        return {"success": True, "updated": updated, "created": created, "per_machine": saved, "skipped": len(invalid),
                "message": (f"{updated} cycle times updated, {saved} cycle times per MAE saved, {created} materials "
                            f"created, {len(invalid)} rows skipped."),
                "details": invalid[:10]}

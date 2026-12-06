
from relowisa_shared.parameters import FIXED

from ..domain import master_rules
from ..domain.nominal_sizes import sizes_of
from ..repositories import cycle_times_repository, loops_repository, machines_repository, materials_repository

BLANK_CYCLE_ROWS = 3


class MaterialCatalog:

    def __init__(self, database, discs, areas, demand, parameters=FIXED):
        self.database = database
        self.discs = discs
        self.areas = areas
        self.demand = demand
        self.parameters = parameters

    def disc_codes(self, choice):
        if choice not in master_rules.DISC_FILTERS:
            return None
        return [m for m, v in self.discs.classification().items() if choice == "any" or choice in v["types"]]

    def listing(self, filters, page, scope, view=None):
        where, args = materials_repository.filter_where(filters, master_rules.terms(filters["q"]),
                                                        self.disc_codes(filters.get("disc")), scope)
        per_page = int(self.parameters.current()["lists.per_page"])
        with self.database.reading() as conn:
            total = materials_repository.count_where(conn, where, args)
            pages = master_rules.page_count(total, per_page)
            page = min(max(1, page), pages)
            rows = materials_repository.page(conn, where, args, per_page, (page - 1) * per_page)
            overall = materials_repository.overall(conn, scope)
            machines = machines_repository.summaries(conn)
            loops = [{"number": n, "description": d} for n, d in sorted(loops_repository.number_descriptions(conn))]
            controllers = materials_repository.controllers(conn)
            machine_sizes = machines_repository.nominal_size_lists(conn)
        if view is not None and view.limited:
            machine_ids, numbers, codes = view.machine_ids(), view.loops(), view.controllers_with_blank()
            machines = [m for m in machines if m["id"] in machine_ids]
            loops = [loop for loop in loops if loop["number"] in numbers]
            controllers = [c for c in controllers if str(c or "").strip().upper() in codes]
        return {"materials": rows, "total": total, "page": page, "pages": pages, "overall": overall,
                "machines": machines, "loops": loops, "controllers": controllers, "machine_sizes": machine_sizes,
                "aap_options": self.areas.catalog(), "sizes": list(sizes_of(self.parameters.current())),
                "settings": self.demand.settings(),
                "years": self.demand.years()}

    def machines_for(self, view):
        with self.database.reading() as conn:
            rows = machines_repository.choices(conn)
        return [r for r in rows if view.can_edit_machine(r["id"])]

    def by_id(self, material_id):
        with self.database.reading() as conn:
            return materials_repository.by_id(conn, material_id)

    def cycle_rows(self, code, editable):
        with self.database.reading() as conn:
            saved = cycle_times_repository.of_material(conn, code) if code else []
        rows = [dict(r, editable=r["machine_id"] in editable) for r in saved]
        return rows + [{"machine_id": None, "code": "", "cycle_time": None, "editable": True}] * BLANK_CYCLE_ROWS

    def create(self, data, plant_id, cycles=None, editable=()):
        if not data["material"]:
            return "Material code is required."
        with self.database.writing() as conn:
            if materials_repository.exists(conn, data["material"]):
                return f"Material {data['material']} already exists."
            materials_repository.insert(conn, dict(data, plant_id=plant_id))
            cycle_times_repository.save_material(conn, data["material"], cycles or {}, editable)
        return None

    def update(self, material_id, data, cycles=None, editable=()):
        with self.database.writing() as conn:
            materials_repository.update(conn, material_id, data)
            current = materials_repository.by_id(conn, material_id)
            if current and cycles is not None:
                cycle_times_repository.save_material(conn, current["material"], cycles, editable)

    def delete(self, material_id):
        with self.database.writing() as conn:
            materials_repository.delete(conn, material_id)

    def codes(self):
        with self.database.reading() as conn:
            return materials_repository.codes(conn)

    def export_rows(self, scope):
        with self.database.reading() as conn:
            return materials_repository.export_rows(conn, scope)

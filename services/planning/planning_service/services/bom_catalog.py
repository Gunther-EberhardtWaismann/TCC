from ..domain import bom_tree
from ..repositories import bom_repository, cycle_times_repository, routing_repository
from .department_imports import material_department


class BomCatalog:

    def __init__(self, database, relations):
        self.database = database
        self.relations = relations

    def build_info(self):
        return self.database.safe_read(routing_repository.build_info)

    def summary(self):
        return self.database.memo("routing.summary", ("bom_links", "material_routings", "work_centers"),
                                  lambda: self.database.safe_read(routing_repository.summary, {}))

    def mast_summary(self):
        return self.database.memo("routing.mast_summary", ("sap_mast", "bom_links"),
                                  lambda: self.database.safe_read(routing_repository.mast_summary))

    def processes(self, codes=None):
        with self.database.reading() as conn:
            heads = [tuple(r) for r in routing_repository.routing_heads(conn, codes)]
            centers = [tuple(r) for r in routing_repository.operation_centers(conn, codes)]
        return bom_tree.processes_of(heads, centers)

    def descriptions(self, codes=None):
        with self.database.reading() as conn:
            return bom_repository.descriptions(conn) if codes is None else bom_repository.descriptions_of(conn, codes)

    def material_info(self, codes):
        codes = [c for c in set(codes) if c]
        with self.database.reading() as conn:
            return routing_repository.material_info(conn, codes)

    def department_of(self, code, policy):
        with self.database.reading() as conn:
            return material_department(conn, policy, code)

    def material_detail(self, code):
        with self.database.reading() as conn:
            found = routing_repository.material_detail(conn, code)
            md04 = self.relations.dependent_links(conn)
            cycles = cycle_times_repository.of_material(conn, code)
        components, used_in = bom_tree.with_md04_detail(code, found["components"], found["used_in"], md04)
        registered = found["registered"]
        known = bool(registered or found["stock"] or found["demand"] or found["routings"] or components or used_in)
        text = (found["requirement_text"][0]["t"] if found["requirement_text"] else "") or ""
        return {"code": code, "known": known, "registered": registered[0] if registered else None,
                "stock": found["stock"], "demand": found["demand"], "requirement_text": text,
                "routings": found["routings"], "operations": found["operations"], "components": components,
                "used_in": used_in, "cycle_times": cycles}

    def work_centers(self):
        with self.database.reading() as conn:
            return routing_repository.work_centers(conn)

    def work_center_detail(self, code, page, per_page, search):
        with self.database.reading() as conn:
            center = routing_repository.work_center(conn, code)
            if not center:
                return None
            fields = routing_repository.work_center_fields(conn, center["id"])
            total, operations = routing_repository.center_operations(conn, center["id"], search, per_page,
                                                                     (page - 1) * per_page)
            stats, controls = routing_repository.center_stats(conn, center["id"])
            machine = routing_repository.machine_of_code(conn, code)
        return {"center": center, "fields": fields, "operations": operations, "total": total, "stats": stats,
                "controls": controls, "machine": machine}

    def missing_descriptions(self):
        with self.database.reading() as conn:
            described = routing_repository.described(conn)
            roles = routing_repository.roles(conn)
            hints = routing_repository.routing_hints(conn)
        return bom_tree.missing_rows(described, roles, hints)

from relowisa_shared.security.departments import NEVER, marks, text_of

from ..repositories import materials_repository, requirements_repository, stock_repository


class MaterialDepartments:

    def __init__(self, conn, policy):
        self.policy = policy
        self.registered = {str(code or "").strip(): policy.department_of(family, controller)
                           for code, family, controller in materials_repository.department_sources(conn)}
        self.md04 = {str(code or "").strip(): policy.controller_department(controller)
                     for code, controller in requirements_repository.controller_of_materials(conn)}

    def of(self, code):
        code = str(code or "").strip()
        if code in self.registered:
            return self.registered[code]
        if code in self.md04:
            return self.md04[code]
        return self.policy.default_department()


def material_department(conn, policy, code):
    code = str(code or "").strip()
    source = materials_repository.department_source(conn, code)
    if source is not None:
        return policy.department_of(*source)
    controller = requirements_repository.controller_of_material(conn, code)
    if controller is not None:
        return policy.controller_department(controller)
    return policy.default_department()


def stock_sql(view, material_expr):
    if not view.limited:
        return "", []
    family_sql, family_args = view.material_sql("m.family", "m.mrp_controller")
    controllers = sorted(view.controllers_with_blank()) or [NEVER]
    registered = "SELECT material FROM materials WHERE material IS NOT NULL"
    parts = [f"{material_expr} IN (SELECT m.material FROM materials m WHERE 1=1{family_sql})",
             f"({material_expr} NOT IN ({registered}) AND {material_expr} IN (SELECT r.material FROM requirements r "
             f"WHERE {text_of('r.mrp_controller')} IN ({marks(controllers)})))"]
    args = list(family_args) + controllers
    if view.policy.default_department() in view.ids:
        parts.append(f"({material_expr} NOT IN ({registered}) AND {material_expr} NOT IN "
                     "(SELECT material FROM requirements WHERE material IS NOT NULL))")
    return " AND (" + " OR ".join(parts) + ")", args


class ImportScope:

    def __init__(self, departments, family=None, visible=None):
        self.departments = frozenset(departments)
        self.family = family
        self.visible = visible

    def whole(self, department):
        return department in self.departments

    def __call__(self, material, department):
        if department in self.departments:
            return True
        return (self.family is not None and (self.visible is None or department in self.visible)
                and self.family(material))


def own_families(view):
    user = view.user
    return {f for f in user.families if view.policy.family_department(f) not in user.managed_departments}


def scope_name(view):
    user = view.user
    if user.admin:
        return None
    if not own_families(view):
        return "departments"
    return "departments and product families" if user.managed_departments else "product families"


class DepartmentImports:

    def __init__(self, leader):
        self.leader = leader

    def scope(self, conn, view, texts=None):
        user = view.user
        if user.admin:
            return None
        if not user.families:
            return ImportScope(view.ids or ())
        if not own_families(view):
            return ImportScope(user.managed_departments)
        return ImportScope(user.managed_departments, self.leader.material_filter(conn, user, texts), view.ids)

    def requirements(self, conn, rows, view, texts=None):
        scope = self.scope(conn, view, texts)
        if scope is None:
            requirements_repository.replace_all(conn, rows)
            return len(rows), 0
        material_at = requirements_repository.COLUMNS.index("material")
        controller_at = requirements_repository.COLUMNS.index("mrp_controller")
        department = view.policy.controller_department
        keep = [r for r in rows if scope(str(r[material_at] or "").strip(), department(r[controller_at]))]
        codes = {code for code in requirements_repository.controller_codes(conn) if scope.whole(department(code))}
        codes |= {str(r[controller_at] or "").strip().upper() for r in keep if scope.whole(department(r[controller_at]))}
        requirements_repository.delete_controllers(conn, sorted(codes))
        if scope.family is not None:
            mine = {material for material, controller in requirements_repository.controller_of_materials(conn)
                    if scope(material, department(controller))}
            mine |= {str(r[material_at] or "").strip() for r in keep if not scope.whole(department(r[controller_at]))}
            requirements_repository.delete_materials(conn, sorted(mine))
        requirements_repository.insert(conn, keep)
        return len(keep), len(rows) - len(keep)

    def stock(self, conn, rows, view):
        scope = self.scope(conn, view)
        if scope is None:
            stock_repository.replace_all(conn, rows)
            return len(rows), 0
        index = stock_repository.COLUMNS.index("material")
        departments = MaterialDepartments(conn, view.policy)

        def mine(code):
            return scope(str(code or "").strip(), departments.of(code))

        keep = [r for r in rows if mine(r[index])]
        codes = {code for code in stock_repository.materials(conn) if mine(code)}
        codes |= {r[index] for r in keep}
        stock_repository.delete_materials(conn, sorted(codes))
        stock_repository.insert(conn, keep)
        return len(keep), len(rows) - len(keep)

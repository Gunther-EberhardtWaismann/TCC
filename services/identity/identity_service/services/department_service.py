import re

from relowisa_shared import families
from relowisa_shared.errors import UserFacingError

from ..repositories import departments_repository as repo
from . import org_tree

CODE = re.compile(r"[A-Z0-9][A-Z0-9_-]{0,19}")


class DepartmentError(UserFacingError):
    pass


def clean_code(text):
    code = re.sub(r"\s+", "", str(text or "")).upper()
    if not CODE.fullmatch(code):
        raise DepartmentError("The code of the department takes 1 to 20 letters, digits, - or _.")
    return code


def clean_controller(text):
    return re.sub(r"\s+", "", str(text or "")).upper()[:20]


class DepartmentService:

    def __init__(self, database, policies, directory):
        self.database = database
        self.policies = policies
        self.directory = directory

    def write(self, work):
        with self.database.writing() as conn:
            result = work(conn)
        self.policies.changed()
        return result

    def page(self):
        policy = self.policies.current()
        in_use = self.directory.controllers_in_use()
        rows = []
        for d in policy.department_list(active_only=False):
            groups = sorted(g["name"] for g in policy.groups.values()
                            if g["active"] and not g["superadmin"]
                            and (g["all_departments"] or d["id"] in policy.group_departments(g)))
            rows.append(dict(d, plant_code=policy.plants.get(d["plant_id"], {}).get("code", ""),
                             families=policy.family_rows([d["id"]], active_only=False),
                             controllers=sorted(c for c, dep in policy.controllers.items() if dep == d["id"]),
                             groups=groups))
        unassigned = sorted(code for code in in_use if code not in policy.controllers)
        names = {d["id"]: d["name"] for d in policy.department_list(active_only=False)}
        assigned = [{"code": code, "department_id": dep, "department": names.get(dep, ""),
                     "counts": in_use.get(code, {})} for code, dep in sorted(policy.controllers.items())]
        return {"departments": rows, "plants": policy.plant_list(False), "default_department": policy.default_department(),
                "unassigned": unassigned, "in_use": in_use, "assigned": assigned,
                "families": policy.family_rows(active_only=False), "names": names}

    def save_department(self, action, department_id, values):
        policy = self.policies.current()

        def work(conn):
            if action == "add":
                code = clean_code(values.get("code"))
                if repo.code_taken(conn, code):
                    raise DepartmentError(f"The department {code} already exists.")
                plant_id = values.get("plant_id") if values.get("plant_id") in policy.plants else policy.default_plant()
                new_id = repo.add(conn, plant_id, code, (values.get("name") or code).strip()[:120])
                if policy.default_department() is None and not repo.count(conn) - 1:
                    repo.make_default(conn, new_id)
                return new_id
            found = repo.get(conn, department_id)
            if found is None:
                raise DepartmentError("Department not found.")
            if action == "save":
                code = clean_code(values.get("code") or found["code"])
                if repo.code_taken(conn, code, department_id):
                    raise DepartmentError(f"The department {code} already exists.")
                plant_id = values.get("plant_id") if values.get("plant_id") in policy.plants else found["plant_id"]
                repo.save(conn, department_id, plant_id, code, (values.get("name") or code).strip()[:120],
                          1 if values.get("active") else 0)
            elif action == "default":
                repo.make_default(conn, department_id)
            elif action == "no_default":
                repo.clear_default(conn)
            elif action == "delete":
                if repo.family_count(conn, department_id):
                    raise DepartmentError("Move the families of this department to another department first.")
                if repo.groups_using(conn, department_id):
                    raise DepartmentError("Take this department out of its groups first.")
                if found["is_default"]:
                    raise DepartmentError("Choose another default department first.")
                repo.delete(conn, department_id)
            return department_id
        return self.write(work)

    def family_department(self, policy, user, value):
        department_id = value if value in policy.departments else None
        if department_id is None:
            raise DepartmentError("Choose the department of the family.")
        if not user.can_department(department_id):
            raise DepartmentError("You can only change the families of the departments you manage.")
        return department_id

    def save_family(self, action, code, values, user):
        policy = self.policies.current()

        def work(conn):
            name = re.sub(r"\s+", " ", str(values.get("name") or "")).strip()[:80]
            if action == "add":
                department_id = self.family_department(policy, user, values.get("department_id"))
                if not name:
                    raise DepartmentError("Enter the name of the family.")
                if repo.family_name_taken(conn, name):
                    raise DepartmentError(f"The family {name} already exists.")
                new_code = families.code_for(name, repo.family_codes(conn))
                repo.add_family(conn, new_code, name, department_id, values.get("sort_order") or repo.next_sort_order(conn))
                return new_code
            found = repo.family(conn, code)
            if found is None:
                raise DepartmentError("Family not found.")
            self.family_department(policy, user, found["department_id"])
            if action == "save":
                department_id = self.family_department(policy, user, values.get("department_id"))
                name = name or found["name"]
                if repo.family_name_taken(conn, name, code):
                    raise DepartmentError(f"The family {name} already exists.")
                repo.save_family(conn, code, name, department_id, values.get("sort_order") or found["sort_order"],
                                 1 if values.get("active") else 0)
            elif action == "delete":
                if any(self.directory.family_usage(code).values()) or any(
                        code in g["family_set"] for g in policy.groups.values()):
                    raise DepartmentError("This family is still used by materials, loops, areas or groups: "
                                          "deactivate it instead.")
                repo.delete_family(conn, code)
            return code
        return self.write(work)

    def save_controllers(self, pairs):
        policy = self.policies.current()

        def work(conn):
            changed = 0
            for raw, department_id in pairs:
                code = clean_controller(raw)
                if not code:
                    continue
                if department_id in policy.departments:
                    repo.assign_controller(conn, code, department_id)
                else:
                    repo.release_controller(conn, code)
                changed += 1
            return changed
        return self.write(work)

    def tree(self, view):
        policy = self.policies.current()
        planning = self.directory.org_planning()
        areas = self.directory.org_areas()
        return org_tree.build(policy, view, planning, areas)

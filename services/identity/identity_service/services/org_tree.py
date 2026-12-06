from relowisa_shared.security.keys import as_key


def machine_row(machine):
    return {"id": as_key(machine.get("id")), "code": str(machine.get("code") or ""),
            "description": str(machine.get("description") or ""), "active": bool(machine.get("active", 1))}


class Org:

    def __init__(self, policy, planning, areas):
        self.policy = policy
        self.machines = {as_key(m.get("id")): m for m in planning.get("machines") or ()}
        self.loops = {as_key(lp.get("number")): lp for lp in planning.get("loops") or ()}
        self.areas = {as_key(a.get("id")): a for a in areas or ()}
        self.machine_area = {as_key(mid): as_key(a.get("id")) for a in areas or () for mid in a.get("machines") or ()}
        self.material_counts = {str(k).upper(): as_key(v) for k, v in (planning.get("materials") or {}).items()}

    def loop_department(self, number):
        loop = self.loops.get(as_key(number)) or {}
        return self.policy.department_of(loop.get("family"), loop.get("mrp_controller"))

    def area_department(self, area_id):
        area = self.areas.get(as_key(area_id)) or {}
        return self.policy.department_of(area.get("family"), None, area.get("department_id"))

    def machine_department(self, machine_id):
        machine = self.machines.get(as_key(machine_id)) or {}
        explicit = as_key(machine.get("department_id"))
        if explicit in self.policy.departments:
            return explicit
        if as_key(machine_id) in self.machine_area:
            return self.area_department(self.machine_area[as_key(machine_id)])
        if as_key(machine.get("loop_num")):
            return self.loop_department(machine.get("loop_num"))
        return self.policy.default_department()

    def area_node(self, area_id):
        area = self.areas[area_id]
        machines = sorted((machine_row(self.machines[m]) for m, a in self.machine_area.items()
                           if a == area_id and m in self.machines), key=lambda m: m["code"])
        return {"id": area_id, "name": str(area.get("name") or ""), "pdcl": str(area.get("pdcl") or ""),
                "machines": machines}

    def department_node(self, department):
        did = department["id"]
        mine_areas = sorted((a for a in self.areas if self.area_department(a) == did),
                            key=lambda a: str(self.areas[a].get("name") or "").casefold())
        family_nodes, placed = [], set()
        for fam in self.policy.family_rows([did], active_only=False):
            code = fam["code"]
            in_family = [a for a in mine_areas if str(self.areas[a].get("family") or "").upper() == code]
            placed |= set(in_family)
            family_nodes.append({"code": code, "name": fam["name"], "active": fam["active"],
                                 "loops": sorted(n for n, lp in self.loops.items()
                                                 if str(lp.get("family") or "").upper() == code),
                                 "materials": self.material_counts.get(code, 0),
                                 "areas": [self.area_node(a) for a in in_family]})
        loose_areas = [self.area_node(a) for a in mine_areas if a not in placed]
        in_areas = {m for m, a in self.machine_area.items() if a in mine_areas}
        loose_machines = sorted((machine_row(m) for mid, m in self.machines.items()
                                 if mid not in in_areas and self.machine_department(mid) == did),
                                key=lambda m: m["code"])
        controllers = sorted(c for c, dep in self.policy.controllers.items() if dep == did)
        return {"id": did, "code": department["code"], "name": department["name"], "active": department["active"],
                "is_default": department["is_default"], "families": family_nodes, "areas": loose_areas,
                "machines": loose_machines, "controllers": controllers}


def build(policy, view, planning, areas):
    org = Org(policy, planning or {}, areas or [])
    plants = []
    for plant in policy.plant_list(False):
        departments = [org.department_node(d) for d in policy.department_list(active_only=False)
                       if d["plant_id"] == plant["id"] and view.sees(d["id"])]
        if departments:
            plants.append({"id": plant["id"], "code": plant["code"], "name": plant.get("name") or "",
                           "departments": departments})
    return {"plants": plants, "default_department": policy.default_department()}

from relowisa_shared import families
from relowisa_shared.parameters import FIXED

from ..domain import demand_rules, leader_rules
from ..repositories import bom_repository, materials_repository
from ..repositories.batches import chunks


class LeaderScope:

    def __init__(self, relations, parameters=FIXED):
        self.relations = relations
        self.parameters = parameters

    def family_materials(self, conn, user):
        registered = {str(code or "").strip(): families.normalize(family)
                      for code, family, _controller in materials_repository.department_sources(conn)}
        allowed = {code for code, family in registered.items() if family in user.families}
        frontier = set(allowed)
        for _ in range(int(self.parameters.current()["sequencing.leader_levels"])):
            found = set()
            for block in chunks(sorted(frontier)):
                for rel in self.relations.relations(conn, parents=block, md04=True):
                    component = str(rel["component"] or "").strip()
                    if component not in allowed and not leader_rules.other_family(registered.get(component), user):
                        found.add(component)
            allowed |= found
            frontier = found
            if not frontier:
                break
        return allowed, registered

    def material_filter(self, conn, user, texts=None):
        allowed, registered = self.family_materials(conn, user)
        texts = texts or {}

        def describe(code):
            return texts.get(code) or bom_repository.master_description(conn, code)

        return leader_rules.MaterialFilter(allowed, registered, user, describe,
                                           demand_rules.family_words(self.parameters.current()))

from ..domain import needs_family_rules
from ..domain.errors import PlanningError
from ..repositories import needs_families_repository, supply_area_repository


class NeedsFamilies:

    def __init__(self, database):
        self.database = database

    def read(self):
        def compute(conn):
            return needs_family_rules.with_groups(needs_families_repository.families(conn),
                                                  needs_families_repository.group_links(conn))
        return self.database.safe_read(compute, needs_family_rules.builtin_rows())

    def families(self):
        return self.database.memo("needs.families", needs_family_rules.TABLES, self.read)

    def find(self, key):
        return next((f for f in self.families() if f["page_key"] == key), None)

    def by_id(self, family_id):
        return next((f for f in self.families() if f["id"] == family_id), None)

    def visible(self, user):
        return needs_family_rules.visible(user, self.families())

    def area_index(self):
        def compute():
            with self.database.reading(rows=False) as conn:
                return needs_family_rules.area_index(supply_area_repository.area_pairs(conn))
        return self.database.memo("needs.area_materials", ("material_supply_area",), compute)

    def area_materials(self, area):
        return self.area_index().get((area or "").strip().upper(), frozenset())

    def member_counts(self, rows):
        return {f["id"]: len(self.area_materials(f["supply_area"])) for f in rows if f["supply_area"]}

    def known_areas(self):
        with self.database.reading(rows=False) as conn:
            return needs_family_rules.known_areas(supply_area_repository.area_names(conn),
                                                  supply_area_repository.area_counts(conn))

    def create(self, raw, order, active, group_ids):
        values = needs_family_rules.clean(raw)
        with self.database.writing() as conn:
            if needs_family_rules.name_taken(needs_families_repository.names(conn), values[0]):
                raise PlanningError(f"The family {values[0]} already exists.")
            key = needs_family_rules.page_key(values[0], needs_families_repository.page_keys(conn))
            family_id = needs_families_repository.insert(conn, key, values,
                                                         order or needs_families_repository.next_order(conn), active)
            needs_families_repository.replace_groups(conn, family_id, group_ids)
        return family_id

    def update(self, family_id, raw, order, active, group_ids):
        with self.database.writing() as conn:
            builtin, layout = self.kind(conn, family_id)
            values = needs_family_rules.clean(dict(raw, layout=layout) if builtin else raw)
            if needs_family_rules.name_taken(needs_families_repository.names(conn), values[0], family_id):
                raise PlanningError(f"The family {values[0]} already exists.")
            needs_families_repository.update(conn, family_id, values, order, active)
            needs_families_repository.replace_groups(conn, family_id, group_ids)

    def delete(self, family_id):
        with self.database.writing() as conn:
            builtin, _layout = self.kind(conn, family_id)
            if builtin:
                raise PlanningError("Built-in families cannot be deleted; deactivate them instead.")
            needs_families_repository.delete(conn, family_id)

    @staticmethod
    def kind(conn, family_id):
        found = needs_families_repository.kind_of(conn, family_id)
        if found is None:
            raise PlanningError("Family not found.")
        return found

    def forget_group(self, group_id):
        with self.database.writing() as conn:
            needs_families_repository.forget_group(conn, group_id)

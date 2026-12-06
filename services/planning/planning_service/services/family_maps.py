from types import MappingProxyType

from ..repositories import (
    loops_repository,
    machines_repository,
    materials_repository,
    org_repository,
    parameters_repository,
)

READERS = MappingProxyType({
    "loops": loops_repository.family_by_number,
    "loops_by_id": loops_repository.family_by_id,
    "materials": materials_repository.family_map,
    "machines": machines_repository.loop_by_id,
    "machine_materials": materials_repository.machine_families,
    "parameters": parameters_repository.machine_map,
    "loop_controllers": loops_repository.controller_by_number,
    "machine_departments": machines_repository.department_by_id,
    "controllers": org_repository.controller_totals,
    "material_controllers": materials_repository.controller_map,
    "loop_numbers": loops_repository.number_by_id,
})
MAPS = frozenset(READERS)


class LocalFamilyMaps:

    def __init__(self, database):
        self.database = database

    def __call__(self, name):
        reader = READERS.get(name)
        return self.database.safe_read(reader, {}) if reader else {}

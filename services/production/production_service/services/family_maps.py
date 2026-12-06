from types import MappingProxyType

from ..repositories import areas_repository

READERS = MappingProxyType({
    "areas": areas_repository.family_map,
    "area_departments": areas_repository.department_map,
    "machine_areas": areas_repository.machine_area_map,
})
MAPS = tuple(READERS)


class LocalFamilyMaps:

    def __init__(self, database):
        self.database = database

    def __call__(self, name):
        reader = READERS.get(name)
        return self.database.safe_read(reader, {}) if reader else {}

    def org_areas(self):
        return self.database.safe_read(areas_repository.org_rows, [])

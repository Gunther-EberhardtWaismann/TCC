from .. import families
from ..errors import UserFacingError
from ..parameters import DEFAULTS


def int_or_zero(value):
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def link_filters(values, default_plant):
    plant = str(values.get("plant") or "").strip()
    return (str(values.get("q") or "").strip().upper(), families.normalize(values.get("family")),
            int(plant) if plant.isdigit() else 0, int_or_zero(default_plant))


class PlantLinks:

    def __init__(self, database, repository):
        self.database = database
        self.repository = repository

    def checked(self, kind):
        if kind not in self.repository.KINDS:
            raise UserFacingError("Choose what to link.")
        return kind

    def rows(self, kind, values, limit=DEFAULTS["lists.link_rows"]):
        kind = self.checked(kind)
        text, family, plant, default_plant = link_filters(values, values.get("default_plant"))
        with self.database.reading() as conn:
            found, total = self.repository.rows(conn, kind, text, family, plant, default_plant, limit)
        return {"rows": found, "total": total}

    def assign(self, payload):
        kind = self.checked(payload.get("kind"))
        plant_id = int_or_zero(payload.get("plant_id"))
        with self.database.writing() as conn:
            if payload.get("scope") == "filtered":
                text, family, plant, default_plant = link_filters(payload.get("filters") or {},
                                                                  payload.get("default_plant"))
                ids = self.repository.ids(conn, kind, text, family, plant, default_plant)
            else:
                ids = [int_or_zero(v) for v in payload.get("ids") or [] if int_or_zero(v)]
            changed = self.repository.assign(conn, kind, ids, plant_id, payload)
        return {"changed": changed}

    def usage(self, default_plant):
        with self.database.reading() as conn:
            effective, explicit = self.repository.usage(conn, int_or_zero(default_plant))
        return {"effective": effective, "explicit": explicit}

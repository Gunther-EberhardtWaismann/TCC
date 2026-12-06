from relowisa_shared.errors import UserFacingError
from relowisa_shared.service.internal import body, reply
from relowisa_shared.web.forms import query, to_int


class InternalRoutes:

    def __init__(self, reference, families, machine_codes, summary, links, options, needs_families, org):
        self.reference = reference
        self.families = families
        self.machine_codes = machine_codes
        self.summary = summary
        self.links = links
        self.options = options
        self.needs_families = needs_families
        self.org = org

    def register(self, app):
        app.route("/internal/reference/version", "GET", self.reference_version)
        app.route("/internal/reference/data", "GET", self.reference_data)
        app.route("/internal/families/<name>", "GET", self.family_map)
        app.route("/internal/machine-codes", "GET", self.codes)
        app.route("/internal/summary", "GET", self.counts)
        app.route("/internal/plant-usage", "GET", self.plant_usage)
        app.route("/internal/filter-options", "GET", self.filter_options)
        app.route("/internal/plant-links", "GET", self.plant_links)
        app.route("/internal/plant-links", "POST", self.assign_links)
        app.route("/internal/groups/forget", "POST", self.forget_group)
        app.route("/internal/org/planning", "GET", self.org_planning)

    def reference_version(self):
        return reply(self.reference.version())

    def reference_data(self):
        return reply(self.reference.snapshot())

    def family_map(self, name):
        return reply(self.families(name))

    def codes(self):
        return reply(self.machine_codes())

    def counts(self):
        return reply(self.summary.counts())

    def plant_usage(self):
        return reply(self.links.usage(query("default_plant")))

    def filter_options(self):
        return reply(self.options.options())

    def plant_links(self):
        values = {key: query(key) for key in ("q", "family", "plant", "default_plant")}
        try:
            return reply(self.links.rows(query("kind"), values, min(5000, to_int(query("limit")) or 500)))
        except UserFacingError as exc:
            return reply({"error": str(exc), "rows": [], "total": 0}, 400)

    def assign_links(self):
        try:
            return reply(self.links.assign(body()))
        except UserFacingError as exc:
            return reply({"error": str(exc)}, 400)

    def org_planning(self):
        return reply(self.org.planning())

    def forget_group(self):
        group_id = to_int(body().get("group_id"))
        if group_id:
            self.needs_families.forget_group(group_id)
        return reply({"ok": True})

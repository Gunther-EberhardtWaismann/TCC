from relowisa_shared.errors import UserFacingError
from relowisa_shared.service.internal import body, reply
from relowisa_shared.timekeeping import clock
from relowisa_shared.web.forms import query, query_list, to_int


class InternalRoutes:

    def __init__(self, statistics, journal, families, links, options, policies):
        self.statistics = statistics
        self.journal = journal
        self.families = families
        self.links = links
        self.options = options
        self.policies = policies

    def register(self, app):
        app.route("/internal/oee/stats", "GET", self.stats)
        app.route("/internal/oee/daily-history", "GET", self.daily_history)
        app.route("/internal/imports/summary", "GET", self.import_summary)
        app.route("/internal/families/<name>", "GET", self.family_map)
        app.route("/internal/plant-usage", "GET", self.plant_usage)
        app.route("/internal/filter-options", "GET", self.filter_options)
        app.route("/internal/plant-links", "GET", self.plant_links)
        app.route("/internal/plant-links", "POST", self.assign_links)
        app.route("/internal/org/areas", "GET", self.org_areas)

    def today(self):
        return clock.today(self.policies.current().plant_zone(None, clock.DEFAULT_ZONE))

    def stats(self):
        return reply(self.statistics.all_stats(self.today()))

    def daily_history(self):
        until = query("until") or self.today().isoformat()
        limit = min(366, to_int(query("limit")) or 60)
        return reply(self.statistics.daily_history(query_list("mae"), until, limit))

    def import_summary(self):
        return reply(self.journal.summary())

    def family_map(self, name):
        return reply(self.families(name))

    def org_areas(self):
        return reply(self.families.org_areas())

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

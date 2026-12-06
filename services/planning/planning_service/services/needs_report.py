import sqlite3
import traceback

from relowisa_shared.db import DATA
from relowisa_shared.parameters import FIXED
from relowisa_shared.timekeeping import clock

from ..domain import disc_series, needs_demand, needs_items, needs_layout, needs_limits, needs_pages, needs_settings
from ..domain.errors import PlanningError
from ..domain.sequencing_board import MONTHS, chosen_month
from ..domain.warehouse_stock import WarehouseStock
from ..repositories import bom_repository, needs_repository, parameters_repository, sequencing_repository
from .department_imports import MaterialDepartments

ITEM_TABLES = tuple(dict.fromkeys(("bom_links", "requirements", "materials", "material_descriptions",
                                   "warehouse_stock", "material_routings") + disc_series.SOURCE_TABLES))


class NeedsReport:

    def __init__(self, database, relations, discs, calculator, families, oee, parameters=FIXED):
        self.database = database
        self.relations = relations
        self.discs = discs
        self.calculator = calculator
        self.families = families
        self.oee = oee
        self.parameters = parameters

    def settings(self):
        return needs_settings.settings_of(self.parameters.current())

    def stamp(self):
        return self.parameters.current().stamp(*needs_settings.STAMP_KEYS)

    def pages(self, user):
        return needs_layout.tabs(self.families.visible(user))

    def stock(self):
        def compute():
            with self.database.reading(rows=False) as conn:
                return WarehouseStock(needs_repository.stock_rows(conn))
        return self.database.memo("needs.stock", ("warehouse_stock",), compute)

    def demand_rows(self):
        texts = self.settings().excluded_texts

        def compute():
            with self.database.reading(rows=False) as conn:
                return tuple(needs_repository.demand_rows(conn, texts))
        return self.database.memo("needs.demand", ("requirements", "materials"), compute, extra=texts)

    def options(self, controllers=None):
        excluded = self.settings().excluded_elements

        def compute():
            with self.database.reading(rows=False) as conn:
                return (tuple(needs_demand.visible_elements(needs_repository.elements_by_use(conn), excluded)),
                        tuple(needs_repository.customers(conn, controllers)), tuple(needs_repository.years(conn)))
        extra = (excluded, None if controllers is None else tuple(sorted(controllers)))
        elements, customers, years = self.database.memo("needs.options", ("requirements",), compute, extra=extra)
        return list(elements), list(customers), list(years)

    def department_filter(self, view):
        if view is None or not view.limited:
            return None
        with self.database.reading(rows=False) as conn:
            departments = MaterialDepartments(conn, view.policy)
        ids = view.ids
        return lambda material: departments.of(material) in ids

    def has_map(self):
        with self.database.reading(rows=False) as conn:
            return bom_repository.has_links(conn)

    def loop_plan(self, loops, today):
        with self.database.reading() as conn:
            configured = needs_limits.configured_months(parameters_repository.last_configured(conn), today)
            fallback = None
            if any(int(loop) not in configured for loop in loops):
                fallback = chosen_month("", sequencing_repository.months_with_demand(conn, MONTHS), today)
        return needs_limits.loop_months(loops, configured, fallback)

    def calculated_loops(self):
        with self.database.reading(rows=False) as conn:
            return needs_repository.loops_with_materials(conn)

    def limit_months(self, today, loops=None):
        shown = [n for n in self.calculated_loops() if loops is None or n in loops]
        return needs_limits.grouped_months(self.loop_plan(shown, today))

    def compute_limits(self, today):
        try:
            loops = self.calculated_loops()
            plan = self.loop_plan(loops, today)
            result_sets = []
            for month in sorted(set(plan.values())):
                results, _warnings = self.calculator.calculate_loops(month, today,
                                                                     [n for n in loops if plan[n] == month])
                result_sets.extend(results.values())
            return needs_limits.summed_limits(result_sets)
        except Exception:
            traceback.print_exc()
            return {}

    def kanban_limits(self, today):
        return self.database.memo("needs.kanban_limits", DATA, lambda: self.compute_limits(today),
                                  extra=(today, self.oee.stats()))

    def item_sources(self):
        with self.database.reading(rows=False) as conn:
            return needs_items.ItemSources(
                kids=needs_items.merged_children(bom_repository.link_pairs(conn), self.relations.dependent_links(conn)),
                descriptions=needs_items.first_descriptions(*needs_repository.description_sources(conn)),
                tn=needs_repository.tn_by_material(conn), universe=needs_repository.requirement_materials(conn))

    def items(self, limits):
        settings = self.settings()

        def compute():
            stock, series = self.stock(), self.discs.classification()
            return tuple(needs_items.build_items(self.item_sources(), stock, series, limits, settings))
        return self.database.memo("needs.items", ITEM_TABLES, compute, extra=(limits, self.stamp()))

    def forecast(self, today):
        settings = self.settings()
        return self.database.memo("needs.forecast", ("requirements", "materials"),
                                  lambda: needs_demand.forecast_totals(self.demand_rows(), today, settings),
                                  extra=(today, self.stamp()))

    def family_page(self, page, filters, today, visible=None):
        family = self.families.find(page)
        if family is None:
            raise PlanningError(f"Unknown family of the requirements indicator: {page}")
        members = self.families.area_materials(family["supply_area"]) if family.get("supply_area") else None
        keep = needs_pages.area_rule(family, members)
        if visible is not None:
            keep = needs_pages.limited(keep, visible, family["layout"] == "valves")
        settings = self.settings()
        stock = self.stock()
        per = needs_demand.demand_by_material(self.demand_rows(), filters, today, settings)
        items = self.items(self.kanban_limits(today))
        forecast = self.forecast(today)
        if family["layout"] == "valves":
            found = needs_pages.valve_rows(stock, per, items, filters, keep, forecast, settings)
        else:
            found = needs_pages.family_rows(needs_layout.spec_of(family, settings.locations), stock, per, items,
                                            filters, keep, forecast, settings)
        found.update(area=family.get("supply_area") or "", area_scope=family.get("area_scope") or "row",
                     area_empty=members is not None and not members)
        return found

    def mrp_page(self, page, filters, today, visible=None):
        settings = self.settings()
        per = needs_demand.demand_by_material(self.demand_rows(), filters, today, settings)
        if visible is not None:
            per = {material: bucket for material, bucket in per.items() if visible(material)}
        return needs_pages.mrp_rows(page, self.stock(), per, filters, settings)

    def page(self, page, filters, today, visible=None):
        if page in needs_settings.MRP_PAGES:
            return self.mrp_page(page, filters, today, visible)
        return self.family_page(page, filters, today, visible)

    def paint_page(self, filters, allowed=None):
        with self.database.reading(rows=False) as conn:
            info = needs_repository.material_controllers(conn)
        return needs_pages.paint_rows(self.stock(), info, filters, allowed, self.settings())

    def prepare(self):
        today = clock.today()
        try:
            self.stock()
            self.demand_rows()
            self.options()
            if self.has_map():
                self.items(self.kanban_limits(today))
        except sqlite3.Error:
            traceback.print_exc()

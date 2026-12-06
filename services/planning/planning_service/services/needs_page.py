from ..domain import needs_layout, needs_settings


class NeedsPage:

    def __init__(self, report, families):
        self.report = report
        self.families = families

    def variants(self, page, filters, today, visible=None):
        data = self.report.page(page, filters, today, visible)
        dated = filters.year or filters.month
        return {"data": data,
                "year": self.report.page(page, filters.changed(year="", month=""), today, visible) if dated else data,
                "element": (self.report.page(page, filters.changed(elements=(), month=""), today, visible)
                            if filters.elements or filters.month else data),
                "pie": self.report.page(page, filters.changed(text=""), today, visible) if filters.text else data}

    def build(self, user, asked, filters, today, allowed=None, view=None):
        tabs = self.report.pages(user)
        family_keys = needs_layout.family_keys(tabs)
        page = asked if asked in dict(tabs) else (family_keys[0] if family_keys else "premises")
        family = self.families.find(page) if page in family_keys else None
        elements, customers, years = self.report.options(allowed)
        map_loaded = self.report.has_map()
        variants, limits = {"data": None}, []
        if page == "paint":
            variants = {"data": self.report.paint_page(filters, allowed)}
        elif page in needs_settings.MRP_PAGES or (page != "premises" and map_loaded):
            variants = self.variants(page, filters, today, self.report.department_filter(view))
            limits = self.report.limit_months(today, view.loops() if view is not None else None)
        return {"pages": tabs, "page": page, "family": family, "layout": family["layout"] if family else page,
                "elements": elements, "customers": customers, "years": years, "map_loaded": map_loaded,
                "variants": variants, "limits": limits, "settings": self.report.settings()}

import hashlib
from dataclasses import dataclass, field
from datetime import date
from types import MappingProxyType

from relowisa_shared.parameters import FIXED

from ..domain import confirmation_matching
from ..domain import indicator_measures as measures
from ..repositories import confirmations_repository, goals_repository, machines_repository
from .row_access import only

VIEW_AREAS = MappingProxyType({"production": "machining", "monthly": "machining", "assembly": "assembly",
                               "setup": "assembly"})
DAILY_VIEWS = ("production", "assembly")
TV_TABLES = ("oee_sheets", "oee_rows", "oee_items", "oee_history", "oee_history_imports", "process_goals",
             "machine_processes", "areas", "area_machines", "ref_machines", "ref_materials", "ref_cycle_times")


@dataclass(frozen=True)
class IndicatorQuery:
    view: str = "production"
    months: tuple = ()
    month: str = ""
    day_from: str = ""
    day_to: str = ""
    pdcl: tuple = ()
    process: tuple = ()
    mae: tuple = ()
    days: frozenset = field(default_factory=frozenset)


def base_path(view):
    return "/indicators" if view == "production" else "/indicators/" + view


class IndicatorPages:

    def __init__(self, database, collector, catalog, parameters=FIXED):
        self.database = database
        self.collector = collector
        self.catalog = catalog
        self.parameters = parameters

    @staticmethod
    def goals(conn, facts, first, last):
        return measures.daily_goals(facts, goals_repository.between(conn, first, last))

    def stamp(self, today, tables=TV_TABLES):
        found = self.database.stamp(tables=tables)
        if found is None:
            return ""
        values = self.parameters.current().stamp("oee.", "tv.")
        return hashlib.sha256(repr((found, today.isoformat(), values)).encode("utf-8")).hexdigest()[:20]

    def area_facts(self, conn, area, first, last, ok):
        return only([f for f in self.collector.collect(conn, str(first), str(last)) if f["area"] == area], ok)

    def build(self, q, today, ok):
        view, area = q.view, VIEW_AREAS[q.view]
        with self.database.reading() as conn:
            available = self.collector.months(conn)
            sel_months = [m for m in q.months if m in available]
            month = measures.month_choice(sel_months[0] if sel_months else q.month, available,
                                          today.strftime("%Y-%m"))
            first_month, last_month = measures.month_range(month)
            month_from, month_to = first_month.isoformat(), last_month.isoformat()
            day_from = measures.iso_day(q.day_from) or month_from
            day_to = measures.iso_day(q.day_to) or month_to
            if day_from > day_to:
                day_from, day_to = day_to, day_from
            year_rows = []
            if view == "monthly":
                year_first, year_last = first_month.replace(month=1, day=1), first_month.replace(month=12, day=31)
                sel_months = sel_months or [month]
                span = (measures.month_range(min(sel_months))[0], measures.month_range(max(sel_months))[1])
            elif view == "setup":
                span = (date.fromisoformat(day_from), date.fromisoformat(day_to))
            else:
                span = (first_month, last_month)
            all_facts = self.area_facts(conn, area, span[0].isoformat(), span[1].isoformat(), ok)
            if view == "monthly":
                year_rows = only([f for f in self.collector.day_totals(conn, year_first.isoformat(),
                                                                         year_last.isoformat())
                                  if f["area"] == area], ok)
            choices, pdcl, process, mae = measures.narrow(year_rows + all_facts, q.pdcl, q.process, q.mae)
            facts = measures.filter_facts(all_facts, pdcl, process, mae)
            chart_facts, days, chart_days = facts, [], []
            if view == "monthly":
                facts = [f for f in facts if f["day"][:7] in sel_months]
                day_from, day_to = year_first.isoformat(), year_last.isoformat()
                chart_facts = measures.filter_facts(year_rows, pdcl, process, mae)
            else:
                if view in DAILY_VIEWS:
                    day_from, day_to = month_from, month_to
                    if q.days:
                        facts = [f for f in facts if int(f["day"][8:]) in q.days]
                facts = [f for f in facts if day_from <= f["day"] <= day_to]
                days = measures.days_between(day_from, day_to)
                if view == "setup":
                    chart_facts = measures.filter_facts(self.area_facts(conn, area, month_from, month_to, ok),
                                                        pdcl, process, mae)
                else:
                    chart_facts = [f for f in chart_facts if month_from <= f["day"] <= month_to]
                chart_days = measures.days_between(month_from, month_to)
            data_days = sorted({int(f["day"][8:]) for f in all_facts if month_from <= f["day"] <= month_to})
            goals = self.goals(conn, facts, day_from, day_to) if view != "monthly" else {}
            month_goals = goals_repository.between(conn, month_from, month_to) if view in DAILY_VIEWS else []
            chart_goals = measures.daily_goals(chart_facts, month_goals) if view in DAILY_VIEWS else {}
            metas = machines_repository.oee_targets(conn) if view != "setup" else {}
        until, total_goal = measures.goal_summary(goals, day_from, day_to, today)
        process_summary = {p: measures.goal_summary(g, day_from, day_to, today)
                           for p, g in measures.goals_by_process(facts, month_goals).items()}
        return {"view": view, "months": available, "month": month, "sel_months": sel_months,
                "day_from": day_from, "day_to": day_to, "choices": choices,
                "sel_pdcl": pdcl, "sel_process": process, "sel_mae": mae, "sel_days": set(q.days),
                "data_days": data_days, "facts": facts, "chart_facts": chart_facts, "days": days,
                "chart_days": chart_days, "chart_goals": chart_goals, "goal_until": until, "goal_total": total_goal,
                "process_goals": measures.goals_by_process(chart_facts, month_goals), "process_summary": process_summary,
                "process_good": measures.good_by_process(facts), "today": today.isoformat(),
                "t": measures.totals(facts), "metas": metas}

    def confirmations(self, q, today, ok):
        with self.database.reading() as conn:
            available = sorted(set(self.collector.months(conn)) | set(confirmations_repository.months(conn)),
                               reverse=True)
            month = measures.month_choice(q.month, available, today.strftime("%Y-%m"))
            first, last = measures.month_range(month)
            day_from = measures.iso_day(q.day_from) or first.isoformat()
            day_to = measures.iso_day(q.day_to) or last.isoformat()
            facts = self.collector.collect(conn, day_from, day_to)
            sap_rows = confirmations_repository.between(conn, day_from, day_to)
        every = confirmation_matching.compare(facts, sap_rows, self.catalog.links())
        rows, pdcls, maes, pdcl, mae = confirmation_matching.report(every, q.pdcl, q.mae, ok)
        return {"months": available, "month": month, "day_from": day_from, "day_to": day_to,
                "pdcls": pdcls, "maes": maes, "sel_pdcl": pdcl, "sel_mae": mae,
                "rows": rows[:int(self.parameters.current()["lists.confirmation_rows"])],
                "count": len(rows), "total_sap": sum(r["sap"] for r in rows),
                "total_oee": sum(r["oee"] for r in rows), "top": confirmation_matching.top_parts(rows)}

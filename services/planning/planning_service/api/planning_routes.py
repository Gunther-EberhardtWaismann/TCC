import traceback
from datetime import datetime

from bottle import request

from relowisa_shared.parameters import for_request
from relowisa_shared.web import context
from relowisa_shared.web.errors import guarded
from relowisa_shared.web.forms import form, json_body, query, query_list, to_int
from relowisa_shared.web.responses import as_json, fail, go

from ..domain import schedule_lines, sequencing_board
from ..domain.errors import PlanningError
from ..services.sequencing_page import SequencingRequest


def chosen(value, options, default):
    return value if value in options else default


def base_date_of(text, today):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return today


class PlanningRoutes:

    def __init__(self, calculator, distribution, sequencing, boards, lookups, views, bom=None):
        self.calculator = calculator
        self.bom = bom
        self.distribution = distribution
        self.sequencing = sequencing
        self.boards = boards
        self.lookups = lookups
        self.views = views

    def register(self, app):
        app.route("/calculations", ["GET", "POST"], self.calculations)
        app.route("/calculations/rule", "POST", self.calculation_rule)
        app.route("/sequencing", "GET", self.sequencing_page)
        app.route("/sequencing/board", "POST", self.save_board)
        app.route("/sequencing/board/reset", "POST", self.reset_board)
        app.route("/allocation", ["GET", "POST"], self.allocation)

    def calculations(self):
        results, summary, loop, machine_id, month, bom = [], {}, 0, 0, "", {}
        if request.method == "POST":
            month = form("month").zfill(2)
            loop, machine_id = to_int(form("loop")), to_int(form("machine_id"))
            try:
                results, summary = self.calculator.calculate(month, loop, machine_id, context.actor().now())
            except Exception as exc:
                traceback.print_exc()
                fail(f"Calculation error: {exc}")
            bom = self.bom_of(results)
        machines, loops = self.lookups.calculation_choices(context.require().departments)
        return self.views.render("calculations", results=results, summary=summary, machines=machines, loops=loops,
                                 bom=bom,
                                 selected_loop=loop, selected_month=month, selected_machine=machine_id,
                                 rule=self.calculator.runner_rule())

    def bom_of(self, results):
        if not results or self.bom is None:
            return {}
        try:
            return self.bom.of(results)
        except Exception:
            traceback.print_exc()
            return {}

    def calculation_rule(self):
        self.calculator.save_rule(form("runner_rule"), to_int(form("runner_pareto_percent"), 80),
                                  to_int(form("runner_share_percent"), 3))
        go("/calculations")

    @guarded("Sequencing error")
    def sequencing_page(self):
        actor = context.actor()
        today = actor.today()
        req = SequencingRequest(
            month=query("month"), family=query("family").strip(), loop=to_int(query("loop")),
            base_date=base_date_of(query("base_date"), today),
            view=chosen(query("view", "loop"), sequencing_board.VIEWS, "loop"),
            elements=query_list("element") or list(schedule_lines.demand_elements(for_request())),
            locations=[s.upper() for s in query_list("storage_location")],
            layout=chosen(query("layout", "lanes"), sequencing_board.LAYOUTS, "lanes"), today=today, now=actor.now(),
            departments=context.require().departments)
        return self.views.render("sequencing", **self.sequencing.build(req))

    def save_board(self):
        actor = context.actor()
        try:
            problems = self.boards.save(json_body() or {}, actor.stamp())
        except PlanningError as exc:
            return as_json({"error": actor.translate(str(exc))}, 400)
        if problems:
            texts = [actor.translate(p) for p in problems]
            return as_json({"error": texts[0], "problems": texts}, 400)
        return as_json({"ok": True})

    def reset_board(self):
        try:
            self.boards.reset(json_body() or {})
        except PlanningError as exc:
            return as_json({"error": context.actor().translate(str(exc))}, 400)
        return as_json({"ok": True})

    def allocation(self):
        actor = context.actor()
        posted = request.method == "POST"
        month = ((form("month") if posted else query("month")) or f"{actor.now().month:02d}").zfill(2)
        try:
            result = self.distribution.run(month, actor.now(), force=posted)
        except Exception as exc:
            traceback.print_exc()
            fail(f"Machine distribution error: {exc}")
        at, _summary = self.distribution.last_run(month)
        if posted:
            print(f"Machine distribution of month {month} recalculated")
        view = actor.departments
        if view.limited:
            result = dict(result, pools=[p for p in result["pools"]
                                         if view.sees(view.material_department(p["family"], p["controller"]))])
        return self.views.render("allocation", result=result, month=month, at=at,
                                 months=list(sequencing_board.MONTHS), wip_words=self.distribution.finished_rule().wip_words)


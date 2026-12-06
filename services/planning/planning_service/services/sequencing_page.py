from dataclasses import dataclass, field

from relowisa_shared import families
from relowisa_shared.parameters import FIXED

from ..domain import ramp_board, schedule_lines, sequencing_board, sequencing_rules
from ..presenters.sequencing_cards import CardPresenter, card_json, field_meta, status_texts
from ..repositories import finished_repository, requirements_repository, sequencing_repository, stock_repository


@dataclass
class SequencingRequest:
    month: str
    family: str
    loop: int
    base_date: object
    view: str
    elements: list
    locations: list
    layout: str
    today: object
    now: object = None
    extra: dict = field(default_factory=dict)
    departments: object = None


class SequencingPage:

    def __init__(self, database, calculator, distribution, positions, boards, bom_down, badges, parameters=FIXED):
        self.parameters = parameters
        self.database = database
        self.calculator = calculator
        self.distribution = distribution
        self.positions = positions
        self.boards = boards
        self.bom_down = bom_down
        self.badges = badges

    def loops(self, departments=None):
        with self.database.reading() as conn:
            loops = sequencing_repository.loops(conn)
            months = sequencing_repository.months_with_demand(conn, sequencing_board.MONTHS)
            locations = stock_repository.storage_locations(conn)
        allowed = departments.loops() if departments is not None else None
        loops = [item for item in loops if allowed is None or item["number"] in allowed]
        for item in loops:
            item["family"] = families.normalize(item["family"]) or ""
        return loops, months, locations

    def selected_family(self, req, loops):
        if req.family.lower() == "all":
            return True, ""
        selected = families.normalize(req.family) or ""
        if not selected and req.loop:
            found = [item["family"] for item in loops if item["number"] == req.loop]
            selected = found[0] if found else ""
        return False, selected

    @staticmethod
    def family_options(req, loops):
        found = {item["family"] for item in loops if item["family"]}
        policy = req.departments.policy if req.departments is not None else None
        if policy is None:
            return sorted(found)
        return sorted(found, key=lambda code: (policy.family_order(code), code))

    @staticmethod
    def label_of(req):
        policy = req.departments.policy if req.departments is not None else None
        return policy.family_name if policy is not None else str

    def base(self, req, loops, months, locations):
        family_options = self.family_options(req, loops)
        return {"loops": loops, "family_options": family_options, "months_with_demand": months,
                "base_date": req.base_date.strftime("%Y-%m-%d"), "view": req.view, "locations_options": locations,
                "locations": req.locations, "processes": [],
                "process_options": [(k, v[0]) for k, v in sequencing_rules.PROCESSES.items()],
                "elements": req.elements,
                "default_elements": list(schedule_lines.demand_elements(self.parameters.current())),
                "status_info": sequencing_board.STATUS_INFO, "layout_mode": req.layout}

    def build(self, req):
        loops, months, locations = self.loops(req.departments)
        month = sequencing_board.chosen_month(req.month, months, req.today)
        all_families, family_selected = self.selected_family(req, loops)
        page = self.base(req, loops, months, locations)
        page.update(month=month, selected_family=family_selected, all_families=all_families)
        if not all_families and not family_selected:
            page.update(chosen=False, all_families=False, groups=[], summary=sequencing_rules.summarize([]),
                        warnings=[], element_options=sorted(set(page["default_elements"] + list(req.elements))),
                        card_json="{}")
            return page
        self.distribution.ensure(month, req.now)
        page.update(self.board(req, month, loops, page["family_options"], family_selected))
        page["chosen"] = True
        return page

    def calculated(self, month, today, loops, family_selected):
        target = [item["number"] for item in loops if family_selected in ("", item["family"])]
        by_loop, warnings = self.calculator.calculate_loops(month, today, target)
        results = [r for number in target for r in by_loop.get(number, [])]
        with self.database.reading() as conn:
            rule = finished_repository.rule(conn)
        results = [r for r in results if rule.is_finished(r.get("material"), r.get("description"))]
        return results, by_loop, warnings

    def cards_of(self, results, req):
        materials = list({r["material"] for r in results if r.get("material")})
        with self.database.reading() as conn:
            demands = requirements_repository.dated_demands(conn, materials, req.elements)
            sizes = sequencing_repository.nominal_sizes(conn, materials)
            setup_table = sequencing_repository.setup_table(conn)
            mrp_elements = requirements_repository.distinct_values(conn, "mrp_element")
            rule = finished_repository.rule(conn)
        values = self.parameters.current()
        per_loop = self.positions.loop_levels()
        deepest = int(values["sequencing.stock_levels"])
        levels = {r["material"]: per_loop.get(r["loop_num"], deepest) for r in results if r.get("material")}
        positions = self.positions.positions(levels, req.locations)
        stocks = {m: p["total"] for m, p in positions.items()}
        cards = sequencing_rules.build_cards(results, demands, stocks, req.base_date, positions, rule,
                                             sequencing_rules.deadlines_of(values))
        for c in cards:
            c["nominal"] = sizes.get(c["material"])
        return materials, cards, sizes, setup_table, mrp_elements

    def groups_of(self, req, cards, loops, family_options, family_selected):
        if req.view == "all":
            return sequencing_board.unified_group(sequencing_rules.sort_ramp(list(cards)), sequencing_rules.summarize)
        return sequencing_board.family_groups(cards, loops, family_options, family_selected,
                                              sequencing_rules.sort_ramp, sequencing_rules.summarize, self.label_of(req))

    def place(self, group, month, facts, warnings):
        rules = self.boards.rules(group["family"], [item["loop"] for item in group["loops"]])
        saved = self.boards.load(group["family"], month)
        ramps, mailbox = ramp_board.arrange_board(group["lane"]["chute"], saved, [item["loop"] for item in group["loops"]],
                                                  self.boards.shape())
        ramps, bounced = ramp_board.enforce(rules, ramps, facts)
        group["lane"]["mailbox_boxes"] = [[c] for c in bounced] + mailbox
        if bounced:
            warnings.append(f"{len(bounced)} cards of {group['title']} went back to the kanban mailbox: their machine "
                            f"no longer runs their nominal size or has no free device of it.")
        for item in group["loops"]:
            item["boxes"] = ramps.get(item["loop"], [])
        group["customized"] = saved is not None
        return {str(k): {"sizes": v["sizes"], "tags": v["tags"], "code": v["code"]} for k, v in rules["loops"].items()}

    def board(self, req, month, loops, family_options, family_selected):
        results, by_loop, warnings = self.calculated(month, req.today, loops, family_selected)
        materials, cards, sizes, setup_table, mrp_elements = self.cards_of(results, req)
        overall = sequencing_rules.summarize(cards)
        groups = self.groups_of(req, cards, loops, family_options, family_selected)
        chutes = sequencing_board.chute_by_loop(results)
        facts = self.boards.facts(materials)
        presenter = CardPresenter(self.badges, {item["number"]: item for item in loops}, facts,
                                  sequencing_rules.stages_of(self.parameters.current()))
        card_data, board_rules, next_id = {}, {}, 0
        for group in groups:
            loops_in = {c["loop_num"] for c in group["cards"]}
            group["lane"] = sequencing_rules.split_lane(group["cards"], sum(chutes.get(n, 0) for n in loops_in))
            if group["family"] is None:
                rb, mb = ramp_board.arrange(group["lane"]["chute"], None, self.boards.shape())
                group["loops"][0]["boxes"], group["lane"]["mailbox_boxes"], group["customized"] = rb, mb, False
            else:
                board_rules[group["family"]] = self.place(group, month, facts, warnings)
            for c in group["cards"]:
                c["id"] = next_id
                next_id += 1
                card_data[c["id"]] = presenter.entry(c)
        bom_down, extra_cards, down_more = self.bom_down.build(
            materials, dict(by_loop), (req.locations, req.elements, req.base_date, sizes),
            lambda missing: self.calculator.calculate_loops(month, req.today, missing)[0])
        for c in extra_cards:
            c["id"] = next_id
            next_id += 1
            card_data[c["id"]] = dict(presenter.entry(c), x=1)
        values = self.parameters.current()
        shown_next = int(values["sequencing.next_cards"])
        for chain in bom_down.values():
            for item in chain:
                matching = [c["id"] for c in extra_cards if c["material"] == item["pn"]]
                item["ids"], item["n"] = matching[:shown_next], len(matching)
        size, per_box = ramp_board.shape_of(values)
        data = {"cards": card_data, "fields": field_meta(), "status": status_texts(),
                "today": req.base_date.strftime("%Y-%m-%d"), "month": month, "dnd": req.view != "all",
                "setups": setup_table, "rules": board_rules, "down": bom_down, "downMore": down_more,
                "shape": {"row": size, "box": per_box, "next": shown_next}}
        element_options = sorted(set(schedule_lines.demand_elements(values)
                                     + tuple(e for e in mrp_elements if e and e != "----->")))
        return {"groups": groups, "summary": overall, "warnings": warnings, "element_options": element_options,
                "card_json": card_json(data)}

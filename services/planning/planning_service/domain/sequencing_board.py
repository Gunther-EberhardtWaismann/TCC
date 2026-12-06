from types import MappingProxyType

from relowisa_shared.platform import CLASS_EXOTIC, CLASS_NO_DEMAND, CLASS_RUNNER

from .sequencing_rules import DEFAULT_STAGES, matches_process

STATUS_INFO = MappingProxyType(
    {
        "overdue": ("Overdue", "negative"),
        "urgent": ("Urgent (≤ 3 d)", "critical"),
        "attention": ("Attention (≤ 7 d)", "warning"),
        "on_time": ("On time", "positive"),
        "no_need": ("No need", "neutral"),
    }
)
CARD_FIELDS = (
    (1, "Part no.", "Recommended", "13", "Material number: 10 digits plus 3 digits of packaging index (000 when there is none)."),
    (2, "Description", "Recommended", "20", "Short description of the part in the language of the plant."),
    (3, "Supplier", "Recommended", "20", "Producing process: the machine of the loop."),
    (
        4,
        "Customer",
        "Recommended",
        "20",
        "Consuming process (supermarket code): BR2/K0A/PSA_K1A for every treated part; pre-machined cylinders G5A, "
        "finished cylinders G5B, housings G2A, plates G4A, pre-machined discs G3A, finished discs G3B (BR2/G0A/PSA_…).",
    ),
    (5, "Qty.", "Recommended", "9", "Pieces per kanban (NPK), 6 digits plus 3 decimals."),
    (6, "Unit", "Recommended", "4", "Unit of measure (1 = pieces)."),
    (7, "Container type", "Recommended", "10", "Standard container (KLT, pallet ...). Not registered in the platform yet."),
    (8, "Kanban no.", "Recommended", "6", "Number of the card in the loop: card n of N."),
    (9, "Kanban position", "Recommended", "1", "Where the card sits on the container. Not registered in the platform yet."),
    (10, "Kanban qty.", "Optional", "6", "Number of cards of the part number in the loop (K = RE + LO + WI + SA)."),
    (11, "Milkrun code", "Optional", "–", "Frequency of the milkrun. Not registered in the platform yet."),
    (12, "Symbol", "Optional", "–", "Free visual symbol; here R = runner and E = exotic."),
    (14, "Date of issue", "Optional", "–", "Date the card was issued: the reference date of the sequencing."),
    (
        15,
        "Barcode",
        "Optional",
        "44",
        "Code 128: K + part number (13) + unit (1) + quantity (9) + supplier (8) + customer (6) + card number (6).",
    ),
    (16, "Supplier / local use data", "Optional", "free", "Free field; here the stock and the need of the card."),
    (17, "Delivery schedule", "Optional", "20", "Need date of the card according to the plan."),
)
MAX_NEXT_CARDS = 4
MAX_DOWN_LEVELS = 4
MAX_DOWN_ITEMS = 8
DOWN_ORDER = MappingProxyType({"treated": 0, "pre_machined": 1, "raw": 2, "component": 3})
CLASS_LETTERS = MappingProxyType({CLASS_RUNNER: "R", CLASS_EXOTIC: "E"})
MONTHS = tuple(f"{m:02d}" for m in range(1, 13))
VIEWS = ("loop", "all")
LAYOUTS = ("lanes", "table")


def stage_of(description, stages=DEFAULT_STAGES):
    if matches_process(description, ["treated"], stages):
        return "treated"
    if matches_process(description, ["pre_machined"], stages):
        return "pre_machined"
    return "finished"


def down_stage(description, parent_stage, stages=DEFAULT_STAGES):
    stage = stage_of(description, stages)
    if stage != "finished":
        return stage
    return "raw" if parent_stage in ("treated", "pre_machined", "raw") else "component"


def chosen_month(asked, months_with_demand, today):
    month = (asked or "").zfill(2)
    if month in MONTHS:
        return month
    current = f"{today.month:02d}"
    if current in months_with_demand or not months_with_demand:
        return current
    earlier = [m for m in months_with_demand if m <= current]
    return earlier[-1] if earlier else months_with_demand[-1]


def walk_down(roots, children_of, levels=MAX_DOWN_LEVELS):
    found = {r: [] for r in roots}
    frontier, seen = {r: [r] for r in roots}, {r: {r} for r in roots}
    for depth in range(1, levels + 1):
        wanted = sorted({m for nodes in frontier.values() for m in nodes})
        if not wanted:
            break
        kids = children_of(wanted)
        nxt = {r: [] for r in roots}
        for root, nodes in frontier.items():
            for node in nodes:
                for rel in kids.get(node, []):
                    comp = rel["component"]
                    if comp in seen[root]:
                        continue
                    seen[root].add(comp)
                    found[root].append((comp, depth, node))
                    nxt[root].append(comp)
        frontier = nxt
    return found


def down_rows(found, desc, stock, links, disc_label, limits=(MAX_DOWN_ITEMS, DEFAULT_STAGES)):
    most, words = limits
    loop_of, machine_of = links
    out, more, shown = {}, {}, set()
    for root, items in found.items():
        rows, stages = [], {root: stage_of(desc.get(root, ""), words)}
        for comp, depth, parent in items:
            stage = stages[comp] = down_stage(desc.get(comp, ""), stages.get(parent, "finished"), words)
            rows.append(
                {
                    "pn": comp,
                    "d": desc.get(comp, ""),
                    "dt": disc_label(comp),
                    "lv": depth - 1,
                    "stage": stage,
                    "st": int(round(stock.get(comp, 0.0))),
                    "loop": loop_of.get(comp),
                    "mc": machine_of.get(comp, ""),
                }
            )
        rows.sort(key=lambda r: (r["lv"], DOWN_ORDER.get(r["stage"], 9), r["pn"]))
        if rows:
            out[root] = rows[:most]
            shown.update(r["pn"] for r in out[root])
            if len(rows) > most:
                more[root] = len(rows) - most
    return out, more, shown


def chute_by_loop(results):
    found = {}
    for r in results:
        if r.get("classification") not in (CLASS_NO_DEMAND, CLASS_EXOTIC):
            found[r["loop_num"]] = found.get(r["loop_num"], 0) + (r.get("chute_max") or 0)
    return found


def family_groups(cards, loops, family_options, family_selected, sort_ramp, summarize, label=str):
    loop_info = {item["number"]: item for item in loops}
    by_family = {}
    for card in cards:
        fam = (loop_info.get(card["loop_num"]) or {}).get("family", "")
        by_family.setdefault(fam, []).append(card)
    groups = []
    for fam in family_options:
        fam_cards = by_family.get(fam)
        if not fam_cards or family_selected not in ("", fam):
            continue
        fam_cards = sort_ramp(fam_cards)
        groups.append(
            {
                "family": fam,
                "title": label(fam),
                "subtitle": "",
                "loops": [
                    dict(
                        loop=item["number"],
                        title=f"Loop {item['number']}" + (f" — {item['description']}" if item["description"] else ""),
                        desc=item["description"],
                        owner=item["owner"],
                        machine=item["machine"] or str(item["number"]),
                    )
                    for item in loops
                    if item["family"] == fam
                ],
                "cards": fam_cards,
                "summary": summarize(fam_cards),
            }
        )
    return groups


def unified_group(ordered, summarize):
    if not ordered:
        return []
    return [
        {
            "title": "Unified ramp (all loops)",
            "subtitle": "",
            "family": None,
            "cards": ordered,
            "loops": [{"loop": None, "title": "Unified ramp (all loops)", "desc": "", "owner": "", "machine": ""}],
            "summary": summarize(ordered),
        }
    ]

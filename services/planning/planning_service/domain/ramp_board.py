import json

from . import npk
from .device_tracker import Tracker

MAX_PER_BOX = 5
RAMP_SIZE = 12
SHAPE = (RAMP_SIZE, MAX_PER_BOX)


def shape_of(values):
    return int(values["sequencing.ramp_size"]), int(values["sequencing.ramp_per_box"])


def card_key(card):
    return card.get("key") or "%s|%s" % (card["material"], card["card_no"])


def material_of(key):
    return str(key).split("|", 1)[0]


def valid_box(materials, per_box=MAX_PER_BOX):
    return 0 < len(materials) <= per_box


def boxes_of(data):
    return [[str(k) for k in box] for box in data if isinstance(box, list) and box]


def parse_layout(text):
    try:
        data = json.loads(text)
        ramps = {int(k): boxes_of(v) for k, v in (data.get("ramps") or {}).items() if str(k).lstrip("-").isdigit()}
        return {"ramps": ramps, "mailbox": boxes_of(data.get("mailbox", []))}
    except (ValueError, TypeError, AttributeError):
        return None


def layout_text(ramps, mailbox):
    return json.dumps({"ramps": {str(k): v for k, v in ramps.items()}, "mailbox": mailbox}, ensure_ascii=False)


class Restorer:

    def __init__(self, cards, per_box=MAX_PER_BOX):
        self.by_key = {card_key(c): c for c in cards}
        self.used = set()
        self.per_box = per_box

    def restore(self, saved_boxes):
        out = []
        for saved_box in saved_boxes or []:
            items = []
            for key in saved_box:
                if key in self.by_key and key not in self.used:
                    items.append(self.by_key[key])
                    self.used.add(key)
            if items:
                out.append(items[:self.per_box])
                out.extend([c] for c in items[self.per_box:])
        return out


def arrange(cards, saved, shape=SHAPE):
    size, per_box = shape
    restorer = Restorer(cards, per_box)
    saved = saved or {}
    ramp_boxes, mailbox = restorer.restore(saved.get("ramp")), restorer.restore(saved.get("mailbox"))
    if len(ramp_boxes) > size:
        mailbox = ramp_boxes[size:] + mailbox
        ramp_boxes = ramp_boxes[:size]
    for card in cards:
        if card_key(card) not in restorer.used:
            (ramp_boxes if len(ramp_boxes) < size else mailbox).append([card])
    return ramp_boxes, mailbox


def arrange_board(cards, saved, loops, shape=SHAPE):
    size, per_box = shape
    restorer = Restorer(cards, per_box)
    saved = saved or {}
    ramps, head = {}, []
    for loop in loops:
        boxes = restorer.restore((saved.get("ramps") or {}).get(loop))
        ramps[loop] = boxes[:size]
        head += boxes[size:]
    for loop, boxes in (saved.get("ramps") or {}).items():
        if loop not in ramps:
            head += restorer.restore(boxes)
    mailbox = head + restorer.restore(saved.get("mailbox"))
    mailbox += [[c] for c in cards if card_key(c) not in restorer.used]
    return ramps, mailbox


def loop_rule(machine, sizes, tags, loop):
    if machine:
        return {"machine": machine[0], "code": machine[1], "sizes": sorted(sizes.get(machine[0], set())),
                "tags": sorted(tags.get(machine[0], set()))}
    return {"machine": None, "code": str(loop), "sizes": [], "tags": []}


def size_problem(info, key, facts):
    size, types = facts.get(material_of(key), (None, frozenset()))
    if size is not None and info["sizes"] and size not in info["sizes"]:
        return f"Machine {info['code']} does not run the nominal size {size} ({material_of(key)})."
    if not npk.machine_takes(info["tags"], types):
        return f"Machine {info['code']} does not run the subcategory {'/'.join(sorted(types))} ({material_of(key)})."
    return ""


def tracker_of(rules):
    family = rules["devices"][0]["family"] if rules["devices"] else None
    return Tracker(rules["devices"], family)


def check_board(rules, ramps, facts):
    problems = []
    for loop, boxes in ramps.items():
        info = rules["loops"].get(loop)
        if info is not None:
            problems += [p for p in (size_problem(info, k, facts) for box in boxes for k in box) if p]
    tracker = tracker_of(rules)
    for loop in sorted(ramps):
        info = rules["loops"].get(loop)
        if not info:
            continue
        machine, have = info["machine"], set()
        for size in sorted({facts.get(material_of(k), (None,))[0] for box in ramps[loop] for k in box} - {None}):
            if tracker.can(machine, size, have):
                tracker.take(machine, size)
                have.add(size)
            else:
                problems.append(f"No free device of the nominal size {size} for machine {info['code']} "
                                f"({tracker.total(size)} devices, already on other machines).")
    return list(dict.fromkeys(problems))


def fits(info, card, facts, tracker, have):
    size, types = facts.get(card["material"], (None, frozenset()))
    ok = not (size is not None and info["sizes"] and size not in info["sizes"]) and npk.machine_takes(info["tags"], types)
    if ok and size is not None and size not in have:
        ok = tracker.can(info["machine"], size, have)
        if ok:
            tracker.take(info["machine"], size)
            have.add(size)
    return ok


def enforce(rules, ramps, facts):
    tracker = tracker_of(rules)
    out, bounced = {}, []
    for loop in sorted(ramps):
        info = rules["loops"].get(loop)
        if not info:
            out[loop] = ramps[loop]
            continue
        have, boxes = set(), []
        for box in ramps[loop]:
            kept = []
            for card in box:
                (kept if fits(info, card, facts, tracker, have) else bounced).append(card)
            if kept:
                boxes.append(kept)
        out[loop] = boxes
    return out, bounced


def parse_ramps(data):
    try:
        ramps = {int(loop): [[str(k) for k in box] for box in boxes if isinstance(box, list) and box]
                 for loop, boxes in (data.get("ramps") or {}).items()}
        mailbox = [[str(k) for k in box] for box in data.get("mailbox", []) if isinstance(box, list) and box]
        return ramps, mailbox
    except (TypeError, ValueError, AttributeError):
        return None, None


def layout_problem(ramps, mailbox, own_loops, shape=SHAPE):
    size, per_box = shape
    if any(loop not in own_loops for loop in ramps):
        return "A card can only go to a ramp of its own product family."
    if any(len(boxes) > size for boxes in ramps.values()):
        return f"The ramp has {size} boxes; the other cards wait in the kanban mailbox."
    every = [box for boxes in ramps.values() for box in boxes] + mailbox
    keys = [k for box in every for k in box]
    if len(set(keys)) != len(keys) or not all(valid_box(box, per_box) for box in every):
        return f"A box holds at most {per_box} cards."
    return ""

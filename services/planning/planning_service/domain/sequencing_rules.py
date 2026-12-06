import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType

from relowisa_shared.platform import CLASS_DEFINE, CLASS_EXOTIC, CLASS_NO_DEMAND, CLASS_RUNNER

SUPPLY_ELEMENTS = ("OrdPla", "OrdPro", "Fornec", "AviPed")
URGENT_LIMIT_DAYS = 3
ATTENTION_LIMIT_DAYS = 7
CLASS_PRIORITY = MappingProxyType({CLASS_RUNNER: 0, CLASS_DEFINE: 1, CLASS_EXOTIC: 2})
NO_DATE = "9999-12-31"
MACHINED_EXPRESSIONS = ("MACH&", "UNFINISH", "PRÉ-USINAD", "PRE USINAD", "PREUSINAD", "PRE MACH", "PRE-MACH", "PREMACH")
TREATED_EXPRESSIONS = ("TREATED", "UNFINISH", "TRATAD")
WIP_EXPRESSIONS = tuple(sorted(set(MACHINED_EXPRESSIONS + TREATED_EXPRESSIONS)))
PROCESSES = MappingProxyType({
    "pre_machined": ("Pre-machined", MACHINED_EXPRESSIONS),
    "treated": ("Treated", TREATED_EXPRESSIONS),
    "finished": ("Finished", ()),
})
STATUSES = ("overdue", "urgent", "attention", "on_time", "no_need")
DEADLINES = (URGENT_LIMIT_DAYS, ATTENTION_LIMIT_DAYS)


@dataclass(frozen=True)
class Stages:
    machined: tuple = MACHINED_EXPRESSIONS
    treated: tuple = TREATED_EXPRESSIONS

    def of(self, process):
        if process == "pre_machined":
            return self.machined
        return self.treated if process == "treated" else ()


DEFAULT_STAGES = Stages()


def stages_of(values):
    return Stages(tuple(values["sequencing.machined_words"]), tuple(values["sequencing.treated_words"]))


def deadlines_of(values):
    return int(values["sequencing.urgent_days"]), int(values["sequencing.attention_days"])


def normalize_text(text):
    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    return plain.upper()


def contains_any(normalized_text, expressions):
    return any(normalize_text(e) in normalized_text for e in expressions)


def matches_process(description, processes, stages=DEFAULT_STAGES):
    processes = [p for p in (processes or []) if p in PROCESSES]
    if not processes:
        return True
    text = normalize_text(description)
    for process in processes:
        if process == "finished":
            if not contains_any(text, stages.machined + stages.treated):
                return True
        elif contains_any(text, stages.of(process)):
            return True
    return False


def card_need_dates(demand, stock, npk, card_count):
    result = []
    cumulative, running = [], 0.0
    for _date, qty, _customers in demand:
        running += qty
        cumulative.append(running)
    pointer = 0
    for j in range(card_count):
        limit = stock + j * npk
        while pointer < len(demand) and cumulative[pointer] <= limit:
            pointer += 1
        if pointer >= len(demand):
            result.append((None, 0.0, 0.0))
        else:
            date, qty, _customers = demand[pointer]
            result.append((date, qty, cumulative[pointer]))
    return result


def status_of(days, deadlines=DEADLINES):
    if days is None:
        return "no_need"
    if days < 0:
        return "overdue"
    if days <= deadlines[0]:
        return "urgent"
    if days <= deadlines[1]:
        return "attention"
    return "on_time"


def days_until(date_text, base_date):
    if not date_text:
        return None, None
    try:
        return date_text, (datetime.strptime(date_text[:10], "%Y-%m-%d").date() - base_date).days
    except ValueError:
        return None, None


def chain_of(position):
    return [dict(m=c["material"], l=c["level"], q=int(round(c["stock"])), p=int(round(c["pieces"])))
            for c in position.get("chain", [])]


def card(row, index, card_count, npk, stock, position, need, deadlines=DEADLINES):
    date, days, qty_on_date = need
    return {
        "loop_num": row.get("loop_num"),
        "machine_code": row.get("machine_code", ""),
        "material": row.get("material", ""),
        "description": " ".join((row.get("description") or "").split()),
        "classification": row.get("classification", ""),
        "card_no": index + 1,
        "cards_total": card_count,
        "pieces_per_card": npk,
        "stock": int(round(stock)),
        "stock_own": int(round(position.get("own", stock))),
        "stock_wip": int(round(position.get("wip", 0))),
        "stock_chain": chain_of(position),
        "need_date": date,
        "days_to_delivery": days,
        "qty_on_date": int(round(qty_on_date)),
        "status": status_of(days, deadlines),
        "takt": row.get("takt_time", 0), "rt_loop": row.get("rt_loop", 0),
        "re": row.get("re", 0), "lo": row.get("lo", 0), "wi": row.get("wi", 0),
        "sa": row.get("sa_total", 0), "sa1": row.get("sa1", 0), "sa2": row.get("sa2", 0),
        "min_pieces": row.get("market_min", 0), "max_pieces": row.get("market_max", 0),
    }


def card_keys(cards):
    repeated = Counter((c["material"], c["card_no"]) for c in cards)
    seen = set()
    for item in cards:
        base = "%s|%s" % (item["material"], item["card_no"])
        if repeated[(item["material"], item["card_no"])] > 1:
            base += "|%s" % (item.get("machine_code") or item.get("loop_num") or "")
        key, copy = base, 1
        while key in seen:
            copy += 1
            key = "%s#%d" % (base, copy)
        seen.add(key)
        item["key"] = key
    return cards


def build_cards(calculation_results, demands, stocks, base_date, positions, rule, deadlines=DEADLINES):
    cards = []
    positions = positions or {}
    for row in calculation_results:
        card_count = int(row.get("kanbans") or 0)
        if card_count <= 0 or row.get("classification") == CLASS_NO_DEMAND:
            continue
        if not rule.is_finished(row.get("material"), row.get("description", "")):
            continue
        material = row.get("material", "")
        npk = int(row.get("npk") or 0) or 1
        stock = stocks.get(material, 0.0)
        position = positions.get(material, {})
        for index, (date, qty_on_date, _cumulative) in enumerate(
                card_need_dates(demands.get(material, []), stock, npk, card_count)):
            date, days = days_until(date, base_date)
            cards.append(card(row, index, card_count, npk, stock, position, (date, days, qty_on_date), deadlines))
    return card_keys(cards)


def sort_ramp(cards):
    cards.sort(key=lambda c: (c["need_date"] or NO_DATE, CLASS_PRIORITY.get(c["classification"], 9),
                              c["material"], c["card_no"]))
    for position, item in enumerate(cards, start=1):
        item["position"] = position
    return cards


def summarize(cards):
    summary = {"total": len(cards), "overdue": 0, "urgent": 0, "attention": 0, "on_time": 0, "no_need": 0,
               "pieces": 0}
    for item in cards:
        summary[item["status"]] += 1
        summary["pieces"] += item["pieces_per_card"]
    return summary


def barcode(item):
    part = "".join(ch for ch in str(item.get("material", "")) if ch.isalnum())
    part = (part + "000" if len(part) == 10 else part.ljust(13, "0"))[:13]
    quantity = f"{int(item.get('pieces_per_card') or 0):06d}000"[-9:]
    return "K" + part + "1" + quantity + "0" * 8 + "0" * 6 + f"{int(item.get('card_no') or 0):06d}"[-6:]


def split_lane(cards, chute_max):
    needed = [c for c in cards if c["status"] != "no_need"]
    return {"chute_max": max(1, int(chute_max or 0)), "chute": needed,
            "supermarket": [c for c in cards if c["status"] == "no_need"]}

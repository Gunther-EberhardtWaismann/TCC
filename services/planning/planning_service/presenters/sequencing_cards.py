import json

from relowisa_shared.web.formatting import fmt_due
from relowisa_shared.web.template_kit import I18nView

from ..domain import ramp_board, sequencing_rules
from ..domain.card_codes import client_code
from ..domain.sequencing_board import CARD_FIELDS, CLASS_LETTERS, STATUS_INFO
from ..domain.sequencing_rules import DEFAULT_STAGES


class CardPresenter:

    def __init__(self, badges, loop_info, facts, stages=DEFAULT_STAGES):
        self.badges = badges
        self.loop_info = loop_info
        self.facts = facts
        self.stages = stages

    def entry(self, c):
        loop = self.loop_info.get(c["loop_num"]) or {}
        return {
            "pn": c["material"], "d": c["description"], "dt": self.badges.disc_label(c["material"]),
            "aap": self.badges.aap_text(c["material"]), "m": c["machine_code"], "l": c["loop_num"],
            "cl": CLASS_LETTERS.get(c["classification"], "D"), "n": c["card_no"], "k": c["cards_total"],
            "q": c["pieces_per_card"], "nom": c["nominal"] or "", "mc": c["machine_code"], "key": ramp_board.card_key(c),
            "st": c["stock"], "so": c["stock_own"], "sw": c["stock_wip"], "sc": c["stock_chain"],
            "nd": c["need_date"] or "", "dd": c["days_to_delivery"], "qd": c["qty_on_date"], "s": c["status"],
            "re": round(c["re"], 2), "lo": round(c["lo"], 2), "wi": round(c["wi"], 2), "sa": round(c["sa"], 2),
            "tk": c["takt"], "rt": c["rt_loop"], "bc": sequencing_rules.barcode(c), "own": loop.get("owner", ""),
            "pos": c["position"], "cli": client_code(loop.get("description", ""), c["description"], self.stages),
            "due": I18nView.translate(fmt_due(c["days_to_delivery"])), "ndf": I18nView.fmt_date(c["need_date"]),
            "sub": sorted(self.facts.get(c["material"], (None, frozenset()))[1])}


def field_meta():
    t = I18nView.t
    return [{"n": n, "label": t(label), "req": t(req), "chars": chars, "text": t(text)}
            for n, label, req, chars, text in CARD_FIELDS]


def status_texts():
    return {k: I18nView.t(v[0]) for k, v in STATUS_INFO.items()}


def card_json(data):
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

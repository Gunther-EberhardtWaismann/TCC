import html

from relowisa_shared.web.template_kit import I18nView

from ..domain import disc_series

MD04_TIP = ("Link taken from the MD04 (dependent requirement of an order): the BoM loaded from the SAP tables does not "
            "have it.")


def aap_tip(areas):
    translate = I18nView.translate
    blocks = []
    for a in areas:
        lines = ["%s %s" % (translate("AAP"), a["code"]) + (" — " + a["name"] if a["name"] else "")]
        if a["storage_location"]:
            lines.append("%s %s%s" % (translate("Storage location"), a["storage_location"],
                                      " (%s)" % a["storage_name"] if a["storage_name"] else ""))
        if a["mrp"]:
            lines.append("%s %s" % (translate("MRP controller"), a["mrp"]))
        if a["categories"]:
            lines.append("%s: %s" % (translate("Kanban cycles") if a["kanban"] else translate("Warehouse cycles"),
                                     a["cycles"]))
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def md04_badge(relation):
    if not relation or relation.get("source") != "md04":
        return ""
    return '<span class="status neutral" title="%s">MD04</span>' % html.escape(MD04_TIP, quote=True)


class MaterialBadges:

    def __init__(self, discs, areas):
        self.discs = discs
        self.areas = areas

    def disc_label(self, material):
        return self.discs.label_of(str(material or "").strip())

    def disc_badge(self, material, short=False):
        info = self.discs.info_of(str(material or "").strip())
        if not info:
            return ""
        series = disc_series.label(info["types"])
        if info["source"] == "description":
            kind = "own"
            tip = "Disc %s: the first digit after the “/” of the description is %s." % (series, series[0])
        else:
            kind = "inh"
            tip = "Disc %s: taken from the disc %s in the bill of materials." % (series, info["from"])
        css = "mix" if len(info["types"]) > 1 else series.lower()
        text = series if short else I18nView.translate("Disc " + series)
        return '<span class="dtag dtag-%s dtag-%s" title="%s">%s</span>' % (
            css, kind, html.escape(I18nView.translate(tip), quote=True), html.escape(text))

    def storage_cell(self, location):
        code = str(location or "").strip()
        name = self.areas.storage_name(code)
        if not name:
            return html.escape(code)
        return '<span title="%s">%s</span>' % (html.escape(name, quote=True), html.escape(code))

    def aap_label(self, material):
        return self.areas.label_of(material)

    def aap_text(self, material):
        return ", ".join(a["code"] for a in self.areas.areas_of(material))

    def aap_badge(self, material, short=False):
        areas = self.areas.areas_of(material)
        if not areas:
            return ""
        shown = areas[:1 if short else self.areas.shown()]
        chips = ['<span class="aap%s" title="%s">%s</span>' % (" aap-k" if a["kanban"] else "",
                                                               html.escape(aap_tip([a]), quote=True),
                                                               html.escape(a["code"])) for a in shown]
        rest = areas[len(shown):]
        if rest:
            chips.append('<span class="aap aap-more" title="%s">+%d</span>' % (html.escape(aap_tip(rest), quote=True),
                                                                               len(rest)))
        return "".join(chips)

    def template_values(self):
        return {"disc_badge": self.disc_badge, "disc_label": self.disc_label, "aap_badge": self.aap_badge,
                "aap_label": self.aap_label, "aap_text": self.aap_text, "md04_badge": md04_badge,
                "storage_cell": self.storage_cell}

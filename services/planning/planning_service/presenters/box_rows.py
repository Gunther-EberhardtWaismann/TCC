from relowisa_shared.web.template_kit import I18nView

from ..domain import box_states


def materials_in(lines):
    found = {}
    for line in lines:
        item = found.setdefault(line["material"], {"material": line["material"], "description": line["description"],
                                                   "quantity": 0, "lines": []})
        item["quantity"] += line["quantity"]
        item["lines"].append(line)
    return list(found.values())


def note_rows(notes):
    box_note = I18nView.t("Box note")
    return [dict(note, line=box_note if note.get("box") else f"{note['material']} · {I18nView.fmt_date(note['date'])}")
            for note in notes]


def with_details(boxes, lines, notes):
    out = []
    for box in boxes:
        own = lines.get(box["id"], [])
        materials = materials_in(own) or [{"material": box["material"], "description": box["description"],
                                           "quantity": box["quantity"], "lines": []}]
        out.append(dict(box, lines=own, materials=materials, mixed=len(materials) > 1, notes=notes.get(box["id"], 0),
                        status_label=box_states.LABELS.get(box["status"], box["status"]),
                        tone=box_states.TONES.get(box["status"], "neutral")))
    return out

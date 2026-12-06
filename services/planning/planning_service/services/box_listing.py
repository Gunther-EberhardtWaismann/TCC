from ..presenters.box_rows import with_details
from ..repositories import box_notes_repository, boxes_repository, line_notes_repository


def note_counts(conn, ids, lines):
    own = box_notes_repository.counts(conn, ids)
    per_line = line_notes_repository.counts(conn, [line["material"] for rows in lines.values() for line in rows])
    return {box_id: own.get(box_id, 0) + sum(per_line.get(pair, 0) for pair in
                                             {(line["material"], line["date"]) for line in lines.get(box_id, [])})
            for box_id in ids}


def listed(conn, controller, status, limit, among=None):
    boxes = boxes_repository.listing(conn, controller, status, limit, among)
    ids = [box["id"] for box in boxes]
    lines = boxes_repository.lines_of(conn, ids)
    return with_details(boxes, lines, note_counts(conn, ids, lines))


def one(conn, box_id):
    box = boxes_repository.by_id(conn, box_id)
    if not box:
        return None
    lines = boxes_repository.lines_of(conn, [box_id])
    return with_details([box], lines, note_counts(conn, [box_id], lines))[0]

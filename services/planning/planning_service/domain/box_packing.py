from relowisa_shared.parameters import DEFAULTS

from .errors import PlanningError

MAX_PER_BOX = 1_000_000


def per_box_of(value):
    try:
        number = int(str(value or "").strip())
    except ValueError:
        number = 0
    if number <= 0 or number > MAX_PER_BOX:
        raise PlanningError("Enter how many pieces go in each box.")
    return number


def mixed_per_box(value, total):
    if str(value or "").strip() in ("", "0"):
        if total <= 0:
            raise PlanningError("Choose at least one line with pieces to put in boxes.")
        return total
    return per_box_of(value)


def materials_of(box):
    found = {}
    for line in box:
        found.setdefault(line["material"], line.get("description") or "")
    return list(found.items())


def pack(lines, per_box):
    boxes, current, room = [], [], per_box
    for line in lines:
        left = line["quantity"]
        while left > 0:
            take = min(left, room)
            current.append(dict(line, quantity=take))
            left -= take
            room -= take
            if room == 0:
                boxes.append(current)
                current, room = [], per_box
    if current:
        boxes.append(current)
    return boxes


def box_count(total, per_box):
    return -(-total // per_box) if per_box else 0


def serial_of(year, number):
    return "%d%06d" % (year, number)


def check_size(count, most=DEFAULTS["schedule.box_batch"]):
    if count > most:
        raise PlanningError(f"At most {most} boxes at a time.")
    if count <= 0:
        raise PlanningError("Choose at least one line with pieces to put in boxes.")

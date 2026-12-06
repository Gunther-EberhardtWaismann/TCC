def as_key(value):
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0

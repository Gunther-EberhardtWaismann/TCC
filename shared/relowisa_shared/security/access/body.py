UNKNOWN = object()


def as_int(value, default=0):
    try:
        text = str(value).strip()
        return int(float(text.replace(",", "."))) if text else default
    except (TypeError, ValueError):
        return default


class Body:

    def __init__(self, method, reader=None, hidden=None):
        self.method = method
        self.reader = reader
        self.hidden = hidden

    def get(self, name):
        if self.hidden is not None:
            return self.hidden.get(name, UNKNOWN)
        return self.reader(name) if self.reader else None

    def for_method(self, method):
        return Body(method, self.reader, self.hidden)

    @property
    def posting(self):
        return self.method == "POST" and self.hidden is None

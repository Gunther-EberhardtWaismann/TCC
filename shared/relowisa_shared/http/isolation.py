import bottle

RESPONSE_FIELDS = ("_status_line", "_status_code", "_cookies", "_headers", "body")


class BottleBinding:

    def __init__(self):
        self.environ = self.read(bottle.request, "environ")
        self.response = {name: self.read(bottle.response, name) for name in RESPONSE_FIELDS}

    @staticmethod
    def read(target, name):
        try:
            return True, getattr(target, name)
        except (AttributeError, RuntimeError):
            return False, None

    def restore(self):
        present, environ = self.environ
        if present:
            bottle.request.environ = environ
        for name, (present, value) in self.response.items():
            if present:
                setattr(bottle.response, name, value)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.restore()
        return False

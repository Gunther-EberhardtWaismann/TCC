import traceback

from bottle import request


class ReferenceHook:

    def __init__(self, replica):
        self.replica = replica

    def __call__(self):
        try:
            self.replica.before_request(request.path)
        except Exception:
            traceback.print_exc()

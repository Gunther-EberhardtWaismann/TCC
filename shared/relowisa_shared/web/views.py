import os

import bottle

from . import template_kit

SHARED_VIEWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")


class Views:

    def __init__(self, folders, extra=None):
        self.lookup = [os.path.abspath(f) for f in folders] + [SHARED_VIEWS]
        self.extra = dict(extra or {})

    def namespace(self):
        values = template_kit.defaults()
        values.update(self.extra)
        return values

    def render(self, name, **values):
        merged = self.namespace()
        merged.update(values)
        return bottle.template(name, template_lookup=self.lookup, **merged)


def shared_views():
    return Views([])

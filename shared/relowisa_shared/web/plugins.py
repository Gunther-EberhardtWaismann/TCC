from bottle import response

from ..i18n import TRANSLATOR, translate_html
from . import context
from .marking import PageMarker


def is_html(result):
    return isinstance(result, str) and (response.content_type or "").startswith("text/html")


class TranslationPlugin:
    name = "relowisa-i18n"
    api = 2

    def apply(self, callback, route):
        def wrapper(*args, **kwargs):
            result = callback(*args, **kwargs)
            ctx = context.current()
            if ctx is not None and is_html(result):
                return translate_html(result, TRANSLATOR, ctx.language, ctx.date_key)
            return result
        return wrapper


class MarkingPlugin:
    name = "relowisa-access"
    api = 2

    def __init__(self, engine):
        self.engine = engine

    def apply(self, callback, route):
        def wrapper(*args, **kwargs):
            result = callback(*args, **kwargs)
            ctx = context.current()
            if ctx is not None and is_html(result):
                return PageMarker(self.engine, ctx.access(), ctx.path).mark(result)
            return result
        return wrapper


def html_by_default():
    response.content_type = "text/html; charset=utf-8"


def no_store_for_html():
    if response.content_type.startswith("text/html"):
        response.set_header("Cache-Control", "no-store")

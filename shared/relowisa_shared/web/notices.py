from bottle import request

from ..platform import NOTICES


def current_notice():
    return NOTICES.get(request.query.get("notice"))

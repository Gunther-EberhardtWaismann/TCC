import json

from bottle import request, response

from ..security.principal import Session


def caller():
    return request.environ.get("relowisa.caller", "")


def session():
    return request.environ.get("relowisa.session") or Session()


def reply(data, status=200):
    response.status = status
    response.content_type = "application/json; charset=utf-8"
    return json.dumps(data, ensure_ascii=False, default=str)


def body():
    try:
        data = request.json
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}

from types import MappingProxyType

from bottle import request

from relowisa_shared.web import context
from relowisa_shared.web.forms import json_body
from relowisa_shared.web.responses import as_json

EMPTY = MappingProxyType({"text": "", "steps": [], "links": []})


def client_address():
    chain = request.environ.get("HTTP_X_FORWARDED_FOR", request.remote_addr or "")
    return chain.split(",")[0].strip()


class AssistantRoutes:

    def __init__(self, assistant, limiter):
        self.assistant = assistant
        self.limiter = limiter

    def register(self, app):
        app.route("/assistant/start", "GET", self.start)
        app.route("/assistant/topic", "GET", self.topic)
        app.route("/assistant", "POST", self.ask)

    def start(self):
        return as_json(self.assistant.start(request.query.get("path", "/"), context.language()))

    def topic(self):
        found = self.assistant.topic(request.query.get("id", ""), context.language())
        if not found:
            return as_json(dict(EMPTY), 404)
        return as_json(found)

    def ask(self):
        actor = context.actor()
        if not self.limiter.allow(client_address()):
            return as_json(dict(EMPTY, text=actor.t("Too many questions in a short time. Wait a moment and try again.")),
                           429)
        data = json_body() or {}
        if not isinstance(data, dict):
            data = {}
        return as_json(self.assistant.answer(str(data.get("message", "")), str(data.get("path", "/"))[:200],
                                             actor.language))

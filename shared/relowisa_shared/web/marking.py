import re

from ..security.access import Body
from ..security.screens import screen_of

FORM = re.compile(r"<form\b([^>]*)>(.*?)</form>", re.I | re.S)
HIDDEN = re.compile(r"<input\b[^>]*type\s*=\s*[\"']hidden[\"'][^>]*>", re.I)
ANCHOR = re.compile(r"<a\b([^>]*)>", re.I)
SUBMIT = re.compile(r"<(button|input)\b([^>]*\bformaction\s*=[^>]*)>", re.I)


def attribute_pattern(name):
    return re.compile(r"\b" + name + r"\s*=\s*(\"([^\"]*)\"|'([^']*)'|([^\s>]+))", re.I)


ACTION = attribute_pattern("action")
METHOD = attribute_pattern("method")
NAME = attribute_pattern("name")
VALUE = attribute_pattern("value")
HREF = attribute_pattern("href")
FORMACTION = attribute_pattern("formaction")


def attribute(regex, text):
    found = regex.search(text)
    if not found:
        return None
    for group in (2, 3, 4):
        if found.group(group) is not None:
            return found.group(group)
    return None


class PageMarker:

    def __init__(self, engine, access, page_path):
        self.engine = engine
        self.access = access
        self.page_path = page_path
        self.cache = {}

    def allowed(self, method, path, hidden):
        key = (method, path, tuple(sorted((hidden or {}).items())))
        if key not in self.cache:
            body = Body(method, hidden=hidden if hidden is not None else {})
            self.cache[key] = self.engine.decide(self.access, method, path, body)
        return self.cache[key]

    def form_tag(self, match):
        attrs, inner = match.group(1), match.group(2)
        if (attribute(METHOD, attrs) or "get").lower() != "post":
            return match.group(0)
        action = attribute(ACTION, attrs)
        path = (action if action else self.page_path).split("?")[0].split("#")[0]
        if not path.startswith("/"):
            return match.group(0)
        hidden = {}
        for tag in HIDDEN.findall(inner):
            name = attribute(NAME, tag)
            if name is not None and name not in hidden:
                hidden[name] = attribute(VALUE, tag) or ""
        if self.allowed("POST", path, hidden):
            return match.group(0)
        return "<form" + attrs + " inert data-readonly=\"1\">" + inner + "</form>"

    def link_tag(self, match):
        attrs = match.group(1)
        href = attribute(HREF, attrs)
        if not href or not href.startswith("/") or " inert" in attrs:
            return match.group(0)
        path = href.split("?")[0].split("#")[0]
        if self.access.policy.screen_level(self.access.user, screen_of(path)) == "none":
            return "<a" + attrs + " hidden inert aria-hidden=\"true\">"
        if self.engine.explicit_rule("GET", path) and not self.allowed("GET", path, None):
            return "<a" + attrs + " inert data-readonly=\"1\" aria-disabled=\"true\">"
        return match.group(0)

    def submit_tag(self, match):
        attrs = match.group(2)
        path = (attribute(FORMACTION, attrs) or "").split("?")[0].split("#")[0]
        if not path.startswith("/") or " disabled" in attrs or self.allowed("POST", path, {}):
            return match.group(0)
        return "<" + match.group(1) + attrs + " disabled data-readonly=\"1\">"

    def hide_filters(self, html):
        hidden = self.access.policy.hidden_params(self.access.user, self.page_path)
        if not hidden or "</head>" not in html:
            return html
        names = ",".join('[name="%s"]' % p for p in hidden)
        fields = ",".join('.field:has([name="%s"])' % p for p in hidden)
        style = "<style>%s,%s{display:none!important}</style>" % (names, fields)
        return html.replace("</head>", style + "</head>", 1)

    def mark(self, html):
        user = self.access.user
        if user.admin or not user.any:
            return html
        html = FORM.sub(self.form_tag, html)
        html = SUBMIT.sub(self.submit_tag, html)
        return self.hide_filters(ANCHOR.sub(self.link_tag, html))

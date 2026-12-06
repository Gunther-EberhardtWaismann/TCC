import re
import unicodedata

from relowisa_shared.i18n import TRANSLATOR

from ..content.topics import SUGGESTIONS, TEXT, TOPICS
from ..content.words import GENERIC, STOP


def normalized(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", " ", plain)


def tokens_of(text):
    return [w for w in normalized(text).split() if len(w) >= 3 and w not in STOP]


def score(topic, tokens, path):
    keywords = set(topic["kw"].split())
    titles = set()
    for title, _steps in topic["t"].values():
        titles.update(tokens_of(title))
    total = 0.0
    for word in tokens:
        if word in keywords:
            total += 3
        elif len(word) >= 5 and any(k.startswith(word[:5]) and len(k) >= 5 for k in keywords):
            total += 1.5
        if word in titles:
            total += 2
    if total and any(path.startswith(p) for p in topic["paths"] if p != "/"):
        total += 1.5
    return total


def page_topic(path):
    if path == "/":
        return TOPICS[0]
    best, size = None, -1
    for topic in TOPICS:
        for prefix in topic["paths"]:
            if prefix != "/" and path.startswith(prefix) and len(prefix) > size:
                best, size = topic, len(prefix)
    return best


def links(topic, lang):
    return [{"label": TRANSLATOR.translate(label, lang), "url": url} for label, url in topic["links"]]


def rendered(topic, lang):
    title, steps = topic["t"][lang]
    return {"title": title, "steps": steps, "links": links(topic, lang)}


def guide_answer(question, path, lang):
    texts = TEXT[lang]
    tokens = tokens_of(question)
    if not tokens or set(tokens) <= GENERIC:
        topic = page_topic(path)
        if topic:
            return {"text": texts["here"], **rendered(topic, lang), "related": [], "source": "offline"}
        return {"text": texts["hello"], "suggestions": SUGGESTIONS[lang], "source": "offline"}
    scored = sorted(((score(t, tokens, path), t) for t in TOPICS), key=lambda x: -x[0])
    if not scored or scored[0][0] < 3:
        return {"text": texts["none"], "suggestions": [t["t"][lang][0] for t in TOPICS[:8]], "source": "offline"}
    best = scored[0][1]
    related = [{"title": t["t"][lang][0], "id": t["id"]} for s, t in scored[1:3] if s >= max(3, scored[0][0] * 0.6)]
    return {"text": "", **rendered(best, lang), "related": related, "source": "offline"}


def topic_by_id(topic_id, lang):
    for topic in TOPICS:
        if topic["id"] == topic_id:
            return {"text": "", **rendered(topic, lang), "related": [], "source": "offline"}
    return None

from ..content.topics import LANGS, SUGGESTIONS, TEXT
from ..domain import topic_matcher


class Assistant:

    def __init__(self, documentation):
        self.documentation = documentation

    @staticmethod
    def language(lang):
        return lang if lang in LANGS else "en-GB"

    def start(self, path, lang):
        lang = self.language(lang)
        topic = topic_matcher.page_topic(path)
        return {"text": TEXT[lang]["hello"], "suggestions": SUGGESTIONS[lang],
                "page": topic["t"][lang][0] if topic else "", "page_id": topic["id"] if topic else ""}

    def topic(self, topic_id, lang):
        return topic_matcher.topic_by_id(topic_id, self.language(lang))

    def answer(self, question, path, lang):
        question = (question or "").strip()[:500]
        path = path or "/"
        lang = self.language(lang)
        found = topic_matcher.guide_answer(question, path, lang)
        if found.get("title") or not question:
            return found
        passages = self.documentation.search(question, lang)
        if passages:
            text = "\n\n".join(f"**{section}**\n{body[:1200]}" for _score, section, body in passages)
            return {"text": text, "steps": [], "links": [], "related": [],
                    "suggestions": found.get("suggestions", [])[:4], "source": "docs"}
        return found

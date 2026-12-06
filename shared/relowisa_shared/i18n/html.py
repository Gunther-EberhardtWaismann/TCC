import html as html_escape
import re

from ..timekeeping import dates

TOKEN = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<textarea\b.*?</textarea>|<!--.*?-->|<[^>]+>)",
                   re.S | re.I)
ATTRIBUTE = re.compile(r"""(\s(?:placeholder|title|aria-label|alt|data-confirm|data-confirm-ok|data-tip)=)(["'])(.*?)\2""",
                       re.S)
NOTICE = re.compile(r"""(\sdata-notice=)(["'])([^|"']*)\|(.*?)\2""", re.S)
TAG_NAME = re.compile(r"</?([a-zA-Z][\w-]*)")
KEEP = re.compile(r"""\stranslate=(["']?)no\1(?=[\s/>])""", re.I)
VOID = frozenset("area base br col embed hr img input link meta source track wbr".split())


def escape_attribute(text):
    return html_escape.escape(text, quote=True)


class HtmlTranslation:

    def __init__(self, translator, code, date_key):
        self.translator = translator
        self.code = code
        self.date_key = date_key

    def words(self, text):
        return dates.in_text(self.translator.translate(text, self.code), self.date_key)

    def tag(self, tag):
        if " " not in tag and "\n" not in tag:
            return tag

        def attribute(m):
            original = html_escape.unescape(m.group(3))
            done = self.words(original)
            return m.group(0) if done == original else f"{m.group(1)}{m.group(2)}{escape_attribute(done)}{m.group(2)}"

        def notice(m):
            original = html_escape.unescape(m.group(4))
            done = self.translator.translate(original, self.code)
            if done == original:
                return m.group(0)
            return f"{m.group(1)}{m.group(2)}{m.group(3)}|{escape_attribute(done)}{m.group(2)}"

        tag = ATTRIBUTE.sub(attribute, tag)
        return NOTICE.sub(notice, tag)

    def page(self, page):
        out = []
        keep = None
        for token in TOKEN.split(page):
            if not token:
                continue
            if keep:
                m = TAG_NAME.match(token) if token.startswith("<") else None
                if m and m.group(1).lower() == keep[0]:
                    keep[1] += -1 if token.startswith("</") else 0 if token.endswith("/>") else 1
                    keep = keep if keep[1] else None
                out.append(token)
                continue
            if token.startswith("<"):
                low = token[:9].lower()
                if low.startswith("<textarea"):
                    end = token.find(">") + 1
                    out.append(self.tag(token[:end]) + token[end:])
                elif low.startswith(("<script", "<style", "<!--")):
                    out.append(token)
                else:
                    keep = kept_element(token)
                    out.append(token if keep else self.tag(token))
            else:
                original = html_escape.unescape(token)
                done = self.words(original)
                out.append(token if done == original else html_escape.escape(done, quote=False))
        return "".join(out)


def kept_element(token):
    m = TAG_NAME.match(token)
    if not m or token.startswith("</") or token.endswith("/>") or not KEEP.search(token):
        return None
    name = m.group(1).lower()
    return None if name in VOID else [name, 1]


def translate_html(page, translator, code, date_key):
    return HtmlTranslation(translator, code, date_key).page(page)

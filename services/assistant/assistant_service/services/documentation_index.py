import math
import os
import re
import threading
import unicodedata
from types import MappingProxyType

DOC_FILES = MappingProxyType({"en-GB": "DOCUMENTATION.en.md", "pt-BR": "DOCUMENTACAO.pt.md", "es-ES": "DOCUMENTACION.es.md",
             "de-DE": "DOKUMENTATION.de.md"})
STOP = frozenset(
    "the and for with how what does this that from into are was were can you your como para que uma uns por com dos "
    "das del los las una una wie der die das und mit ein eine kann ich von zum zur oder est son por cual cuales onde "
    "donde where which quais qual".split())
PASSAGE = 900


def words_of(text):
    plain = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return [w for w in re.split(r"[^a-z0-9]+", plain) if len(w) >= 3 and w not in STOP]


def locate_docs(start):
    configured = os.environ.get("RELOWISA_DOCS_DIR", "").strip()
    if configured:
        return configured
    folder = os.path.abspath(start)
    while True:
        candidate = os.path.join(folder, "docs")
        if os.path.exists(os.path.join(candidate, DOC_FILES["en-GB"])):
            return candidate
        parent = os.path.dirname(folder)
        if parent == folder:
            return os.path.join(os.path.abspath(start), "docs")
        folder = parent


def passages(lines):
    chunks, heading, buffer = [], "", []

    def flush():
        text = "\n".join(buffer).strip()
        if text:
            chunks.append({"section": heading, "text": text})
        buffer.clear()

    for line in lines:
        if line.startswith("#"):
            flush()
            heading = line.lstrip("# ").strip()
            continue
        if not line.strip():
            continue
        size = len("\n".join(buffer))
        if buffer and (size + len(line) > PASSAGE or line.startswith(("- ", "* ", "|")) and size > PASSAGE // 2):
            flush()
        buffer.append(line)
    flush()
    return chunks


def build_index(lines):
    chunks = passages(lines)
    frequency = {}
    for chunk in chunks:
        chunk["words"] = set(words_of(chunk["section"] + " " + chunk["text"]))
        for word in chunk["words"]:
            frequency[word] = frequency.get(word, 0) + 1
    return {"chunks": chunks, "idf": {w: math.log(1 + len(chunks) / n) for w, n in frequency.items()}}


class DocumentationIndex:

    def __init__(self, folder):
        self.folder = folder
        self._lock = threading.Lock()
        self._indexes = {}

    def read_lines(self, lang):
        path = os.path.join(self.folder, DOC_FILES.get(lang, DOC_FILES["en-GB"]))
        try:
            with open(path, encoding="utf-8") as handle:
                return handle.read().split("\n")
        except OSError:
            return []

    def index(self, lang):
        with self._lock:
            found = self._indexes.get(lang)
        if found is not None:
            return found
        built = build_index(self.read_lines(lang))
        with self._lock:
            return self._indexes.setdefault(lang, built)

    def search(self, query, lang="en-GB", limit=2):
        index = self.index(lang)
        wanted = words_of(query)
        if not wanted or not index["chunks"]:
            return []
        scored = []
        for chunk in index["chunks"]:
            total, matched = 0.0, 0
            for word in wanted:
                if word in chunk["words"]:
                    total += index["idf"].get(word, 1.0)
                    matched += 1
                elif len(word) >= 5:
                    hit = next((x for x in chunk["words"] if x.startswith(word[:5])), None)
                    if hit:
                        total += 0.5 * index["idf"].get(hit, 1.0)
                        matched += 1
            if any(word in words_of(chunk["section"]) for word in wanted):
                total *= 1.25
            if total and matched >= max(1, (len(wanted) + 1) // 2):
                scored.append((total, chunk["section"], chunk["text"]))
        scored.sort(key=lambda x: -x[0])
        return scored[:limit]

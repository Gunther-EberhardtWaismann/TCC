from relowisa_shared.parameters import FIXED

from ..domain import disc_series
from ..repositories import bom_repository


class DiscClassification:

    def __init__(self, database, parameters=FIXED):
        self.database = database
        self.parameters = parameters

    def compute(self, words=disc_series.DEFAULT_WORDS):
        with self.database.reading(rows=False) as conn:
            return disc_series.classify_flow(bom_repository.descriptions(conn), bom_repository.link_pairs(conn), words)

    def words(self):
        return disc_series.words_of(self.parameters.current())

    def classification(self):
        values = self.parameters.current()
        words = disc_series.words_of(values)
        return self.database.memo("disc.classification", disc_series.SOURCE_TABLES, lambda: self.compute(words),
                                  values.stamp(*disc_series.WORD_KEYS))

    def types_of(self, material):
        info = self.classification().get(material)
        return info["types"] if info else frozenset()

    def label_of(self, material):
        return disc_series.label(self.types_of(material))

    def labels(self, materials):
        data = self.classification()
        return {m: disc_series.label(data[m]["types"]) for m in set(materials) if m in data}

    def info_of(self, material):
        return self.classification().get(material)

    def state(self):
        return self.database.stamp(disc_series.SOURCE_TABLES)

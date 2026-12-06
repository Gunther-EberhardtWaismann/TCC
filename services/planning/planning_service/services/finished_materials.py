from ..domain import finished_rule
from ..repositories import finished_repository

SAMPLE = 12


class FinishedMaterials:

    def __init__(self, database):
        self.database = database

    def rule(self):
        with self.database.reading() as conn:
            return finished_repository.rule(conn)

    def page(self, check=""):
        code = " ".join(str(check or "").split()).upper()[:40]
        with self.database.reading() as conn:
            rule = finished_repository.rule(conn)
            saved = finished_repository.saved(conn)
            rows = finished_repository.known_materials(conn)
            descriptions = finished_repository.description_of(conn, code) if code else ("", "")
        return {"rule": rule, "saved": saved, "counts": finished_rule.counts(rule, rows), "check": code,
                "verdict": rule.explain(code, *descriptions) if code else None,
                "check_descriptions": [d for d in descriptions if d], "fields": finished_rule.to_settings(rule),
                "problems": [], "changes": None}

    def save(self, posted):
        rule, problems = finished_rule.parse(*posted)
        if problems:
            return None, problems
        with self.database.writing() as conn:
            old = finished_repository.rule(conn)
            rows = finished_repository.known_materials(conn)
            finished_repository.save(conn, finished_rule.to_settings(rule))
        gained, lost = finished_rule.changes(old, rule, rows)
        return {"gained": len(gained), "lost": len(lost), "gained_codes": gained[:SAMPLE],
                "lost_codes": lost[:SAMPLE]}, []

    def failed_page(self, posted, problems):
        page = self.page()
        names = ("finished_prefixes", "finished_strip_letters", "finished_patterns", "finished_wip_words",
                 "finished_always", "finished_never")
        fields = dict(zip(names, posted))
        fields["finished_strip_letters"] = "1" if posted[1] else "0"
        page.update(fields=fields, problems=problems)
        return page

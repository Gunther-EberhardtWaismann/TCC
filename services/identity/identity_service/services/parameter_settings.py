from relowisa_shared.parameters import SECTION_BY_KEY, SECTIONS, ParameterSet, parse, problem_text, setting_key, text_of
from relowisa_shared.parameters.kinds import LISTS

from ..repositories import settings_repository


def rows_of(parameter, text):
    return max(3, min(10, len(str(text or "").splitlines()) + 1)) if parameter.kind in LISTS else 1


class ParameterSettings:

    def __init__(self, database, policies):
        self.database = database
        self.policies = policies

    def current(self):
        return ParameterSet(self.policies.current().settings)

    def overview(self):
        values = self.current()
        return {"sections": [{"key": s.key, "title": s.title, "intro": s.intro, "count": len(s.parameters),
                              "changed": sum(1 for p in s.parameters if values.changed(p.key))} for s in SECTIONS],
                "total": sum(len(s.parameters) for s in SECTIONS),
                "changed": sum(1 for s in SECTIONS for p in s.parameters if values.changed(p.key))}

    def page(self, key, posted=None, problems=None, general=()):
        section = SECTION_BY_KEY[key]
        values = self.current()
        problems = problems or {}
        fields = []
        for p in section.parameters:
            shown = posted[p.key] if posted is not None else values.text(p.key)
            default = text_of(p, p.default)
            fields.append({"parameter": p, "key": p.key, "text": shown, "default": default,
                           "changed": values.changed(p.key), "problem": problems.get(p.key, ""),
                           "rows": rows_of(p, shown if shown else default), "list": p.kind in LISTS,
                           "long_default": len(default) > 60 or "\n" in default})
        return {"section": section, "sections": SECTIONS, "fields": fields, "problems": problems,
                "general": list(general), "changed": sum(1 for f in fields if f["changed"])}

    @staticmethod
    def chosen_values(section, posted):
        problems, chosen = {}, {}
        for p in section.parameters:
            raw = str(posted.get(p.key, "") or "").strip()
            if not raw:
                chosen[p.key] = p.default
                continue
            value, problem, detail = parse(p, raw)
            if problem:
                problems[p.key] = problem_text(p, problem, detail)
            else:
                chosen[p.key] = value
        return chosen, problems

    def save(self, key, posted):
        section = SECTION_BY_KEY[key]
        chosen, problems = self.chosen_values(section, posted)
        general = [] if problems else [m for m in (check(chosen) for check in section.checks) if m]
        if problems or general:
            return None, problems, general
        before = self.current()
        with self.database.writing() as conn:
            for p in section.parameters:
                if chosen[p.key] == p.default:
                    settings_repository.remove(conn, setting_key(p.key))
                else:
                    settings_repository.save(conn, setting_key(p.key), text_of(p, chosen[p.key]))
        self.policies.changed()
        return [p.key for p in section.parameters if chosen[p.key] != before.get(p.key)], {}, []

    def reset(self, key):
        section = SECTION_BY_KEY[key]
        with self.database.writing() as conn:
            for p in section.parameters:
                settings_repository.remove(conn, setting_key(p.key))
        self.policies.changed()
        return len(section.parameters)

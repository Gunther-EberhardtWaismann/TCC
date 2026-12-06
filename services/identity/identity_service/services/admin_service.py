from types import MappingProxyType

from relowisa_shared import families
from relowisa_shared.errors import UserFacingError
from relowisa_shared.parameters import for_policy
from relowisa_shared.platform import ADMIN_GROUP
from relowisa_shared.security.filters import FIELDS
from relowisa_shared.security.imports_catalog import FAMILY_IMPORTS, GROUPS, KINDS
from relowisa_shared.security.policy import LEVELS
from relowisa_shared.security.screens import screen_keys, screens
from relowisa_shared.timekeeping import clock, dates

from ..repositories import (
    codes_repository,
    grants_repository,
    groups_repository,
    plants_repository,
    settings_repository,
)
from .claims import is_object_id
from .principal_service import configured_pairs, sort_groups

PLANT_TABLES = ("materials", "machines", "loops", "areas")
LINK_KINDS = MappingProxyType({"materials": "Materials", "machines": "Machines", "loops": "Loops", "areas": "Areas"})
SHORTCUTS = (("Materials", "/materials", "box"), ("Machines", "/machines", "cpu"), ("Loops", "/loops", "repeat"),
             ("Parameters", "/parameters", "sliders"), ("Areas", "/areas", "layers"),
             ("OEE settings", "/oee/settings", "sliders"), ("Imports", "/imports", "upload"),
             ("Audit and retention", "/audit", "list"), ("Database", "/database", "database"),
             ("SQL query", "/query", "terminal"))
SETTINGS = (
    ("announcement", "Announcement for everybody", "text", "Shown at the top of every page while it is filled in."),
    ("footer_text", "Footer text", "line", "{year} becomes the current year. Empty: the text of config.py."),
    ("footer_links", "Footer links", "text", "One link per line: label | address."),
    ("audit_months", "Keep the audit log (months)", "number", "Empty: RELOWISA_AUDIT_MONTHS or 12."),
    ("log_days", "Keep the execution log of the terminal (days)", "number", "Empty: 90."),
)


class AdminError(UserFacingError):
    pass


def families_text(values):
    return ",".join(sorted({families.normalize(v) for v in values if families.normalize(v)}))


def departments_text(values):
    values = [str(v).strip() for v in values]
    if "*" in values:
        return "*"
    return ",".join(str(n) for n in sorted({int(v) for v in values if v.isdigit()}))


def known_values(policy, values):
    fams = ",".join(sorted(code for code in str(values.get("families") or "").split(",") if code in policy.families))
    departments = str(values.get("departments") or "")
    if departments != "*":
        departments = ",".join(str(n) for n in sorted(int(v) for v in departments.split(",")
                                                       if v.isdigit() and int(v) in policy.departments))
    return dict(values, families=fams, departments=departments)


def organisation(policy):
    departments = policy.department_list(active_only=False)
    by_department = [(d, policy.family_rows([d["id"]], active_only=False)) for d in departments]
    return {"departments": departments, "family_groups": [(d, rows) for d, rows in by_department if rows],
            "plant_codes": {p["id"]: p["code"] for p in policy.plants.values()}}


def subject_label(policy, subject):
    kind, _, key = subject.partition(":")
    if kind == "g" and key.isdigit() and int(key) in policy.groups:
        return policy.groups[int(key)]["name"]
    return subject


def selectable_groups(policy):
    return sorted((g for g in policy.groups.values() if g["active"] and not g["superadmin"]),
                  key=lambda g: (not g["builtin"], g["name"]))


def recognition(group, seen_on, settings):
    written = (group.get("entra_id") or "").strip()
    if is_object_id(written):
        return "code", written, False
    if not written and group["name"].upper() in settings:
        return "setting", "", False
    return "name", written, not seen_on


def unlinked_codes(policy, rows, limit=None):
    limit = int(for_policy(policy)["lists.unlinked_rows"]) if limit is None else limit
    found = {}
    for row in rows:
        names, unknown = sort_groups([row["code"]], policy)
        if names or not unknown:
            continue
        item = found.setdefault(row["code"].lower(), {"code": row["code"], "seen_on": ""})
        item["seen_on"] = max(item["seen_on"], row["seen_on"] or "")
    ordered = sorted(found.values(), key=lambda item: item["code"].lower())
    return sorted(ordered, key=lambda item: item["seen_on"], reverse=True)[:limit]


def last_sign_ins(policy, rows):
    found = {}
    for row in rows:
        for name in sort_groups([row["code"]], policy)[0]:
            found[name] = max(found.get(name, ""), row["seen_on"] or "")
    return found


class AdminService:

    def __init__(self, database, policies, directory):
        self.database = database
        self.policies = policies
        self.directory = directory

    def write(self, work):
        with self.database.writing() as conn:
            result = work(conn)
        self.policies.changed()
        return result

    def overview(self):
        with self.database.reading() as conn:
            counts = {"groups": groups_repository.count_active(conn), "plants": plants_repository.count_active(conn)}
            counts.update(grants_repository.counts(conn))
        return {"counts": counts, "changes": self.directory.recent_changes(12), "shortcuts": SHORTCUTS}

    def plants(self):
        policy = self.policies.current()
        default = policy.default_plant()
        usage, _explicit = self.directory.plant_usage(default)
        with self.database.reading() as conn:
            rows = plants_repository.all_rows(conn)
        for p in rows:
            p["counts"] = {t: usage.get(t, {}).get(p["id"], 0) for t in PLANT_TABLES}
        return {"plants": rows, "default_plant": default, "default_zone": clock.DEFAULT_ZONE}

    def save_plant(self, action, plant_id, code, name, active):
        policy = self.policies.current()

        def work(conn):
            if action == "add":
                if not code:
                    raise AdminError("Enter the code of the plant.")
                if plants_repository.code_taken(conn, code):
                    raise AdminError(f"The plant {code} already exists.")
                plants_repository.add(conn, code, name)
            elif action == "save":
                if code and plants_repository.code_taken(conn, code, plant_id):
                    raise AdminError(f"The plant {code} already exists.")
                plants_repository.save(conn, plant_id, code, name, 1 if active else 0)
            elif action == "default":
                settings_repository.save(conn, "default_plant", str(plant_id))
            elif action == "delete":
                if plants_repository.count_all(conn) <= 1:
                    raise AdminError("The last plant cannot be deleted.")
                _effective, explicit = self.directory.plant_usage(policy.default_plant())
                used = sum(explicit.get(t, {}).get(plant_id, 0) for t in PLANT_TABLES)
                if used:
                    raise AdminError("Move the materials, machines, loops and areas of this plant to another plant "
                                     "first.")
                plants_repository.delete(conn, plant_id)
        self.write(work)

    @staticmethod
    def save_levels(conn, subject, levels):
        for key in screen_keys():
            level = levels.get(key, "")
            if level in LEVELS:
                grants_repository.set_screen_level(conn, key, subject, level)
            else:
                grants_repository.clear_screen_level(conn, key, subject)

    def groups(self):
        policy = self.policies.current()
        settings = {name.upper() for name in configured_pairs()}
        with self.database.reading() as conn:
            seen_codes = codes_repository.all_rows(conn)
        last = last_sign_ins(policy, seen_codes)
        rows = []
        for g in sorted(policy.groups.values(), key=lambda g: (not g["builtin"], g["name"])):
            plants = sorted(policy.plants[p]["code"] for p in policy.plant_links.get("g:%d" % g["id"], ())
                            if p in policy.plants)
            seen_on = last.get(g["name"], "")
            kind, written, warn = recognition(g, seen_on, settings)
            rows.append(dict(g, seen_on=seen_on, plants=plants, recognized=kind, written=written, warn=warn))
        return dict(organisation(policy), groups=rows, unlinked=unlinked_codes(policy, seen_codes),
                    choices=selectable_groups(policy))

    def link_code(self, code, gid):
        code = (code or "").strip()
        if not code:
            raise AdminError("Choose the code of the AD group.")
        policy = self.policies.current()
        group = policy.groups.get(gid)
        if not group or not group["active"] or group["superadmin"]:
            raise AdminError("Choose the group that receives the AD group.")
        written = (group.get("entra_id") or "").strip()
        if is_object_id(written) and written.lower() != code.lower():
            raise AdminError(f"The group {group['name']} already has the Object ID {written}. "
                             "To change it, open the group and edit the field.")

        self.write(lambda conn: groups_repository.set_entra(conn, gid, code))
        return group["name"]

    def create_group(self, values):
        if not values["name"]:
            raise AdminError("Enter the name of the group.")
        values = known_values(self.policies.current(), values)

        def work(conn):
            if groups_repository.name_taken(conn, values["name"]):
                raise AdminError(f"The group {values['name']} already exists.")
            return groups_repository.create(conn, values)
        return self.write(work)

    def group(self, gid):
        policy = self.policies.current()
        group = policy.groups.get(gid)
        if not group:
            raise AdminError("Group not found.")
        filters = sorted(((k[0], k[1], v) for k, v in policy.filters.get("g:%d" % gid, {}).items()))
        return dict(organisation(policy), g=group, plants=policy.plant_list(False),
                    linked=policy.plant_links.get("g:%d" % gid, set()), screens=screens(),
                    grants=policy.screens.get("g:%d" % gid, {}), filters=filters, fields=FIELDS)

    def save_group(self, gid, action, values, plant_ids, levels):
        subject = "g:%d" % gid
        deleted = []
        values = known_values(self.policies.current(), values)

        def work(conn):
            group = groups_repository.get(conn, gid)
            if group is None:
                raise AdminError("Group not found.")
            if action == "delete":
                if group["builtin"]:
                    raise AdminError("Built-in groups cannot be deleted; deactivate them instead.")
                groups_repository.delete(conn, gid)
                grants_repository.forget_subject(conn, subject)
                deleted.append(gid)
            elif action == "save":
                name = values["name"] or group["name"]
                if group["builtin"]:
                    name = group["name"]
                elif groups_repository.name_taken(conn, name, gid):
                    raise AdminError(f"The group {name} already exists.")
                superadmin, active = values["superadmin"], values["active"]
                if group["name"] == ADMIN_GROUP:
                    superadmin, active = 1, 1
                groups_repository.update(conn, gid, dict(values, name=name, superadmin=superadmin, active=active))
                grants_repository.replace_plant_links(conn, subject, plant_ids)
            elif action == "screens":
                self.save_levels(conn, subject, levels)
        self.write(work)
        for group_id in deleted:
            self.directory.forget_group(group_id)

    def screens_page(self):
        policy = self.policies.current()
        return {"screens": screens(), "groups": selectable_groups(policy), "grants": policy.screens}

    def save_screens(self, levels_by_subject):
        policy = self.policies.current()

        def work(conn):
            for g in policy.groups.values():
                subject = "g:%d" % g["id"]
                for key in screen_keys():
                    level = levels_by_subject.get((subject, key))
                    if level is None:
                        continue
                    if level in LEVELS:
                        grants_repository.set_screen_level(conn, key, subject, level)
                    else:
                        grants_repository.clear_screen_level(conn, key, subject)
        self.write(work)

    def imports_page(self):
        policy = self.policies.current()
        titles = {k: title for k, title, *_ in KINDS}
        cards = [(title, [(k, titles[k]) for k in keys if k in titles]) for title, keys in GROUPS]
        chosen = {k: policy.import_groups(k) for k in titles}
        allowed = {k: (groups if groups is not None else policy.default_import_groups(k)) for k, groups in chosen.items()}
        return {"groups": selectable_groups(policy), "cards": cards, "allowed": allowed,
                "standard": {k for k, groups in chosen.items() if groups is None}, "family_cards": FAMILY_IMPORTS}

    def reset_imports(self):
        self.write(grants_repository.reset_imports)

    def save_imports(self, chosen_by_kind):
        policy = self.policies.current()
        valid = {g["id"] for g in selectable_groups(policy)}

        def work(conn):
            for kind, *_ in KINDS:
                ids = sorted({int(v) for v in chosen_by_kind.get(kind, ()) if str(v).isdigit() and int(v) in valid})
                grants_repository.save_import(conn, kind, ids)
        self.write(work)

    def filters_page(self, edit_id, field):
        policy = self.policies.current()
        with self.database.reading() as conn:
            rows = grants_repository.filter_rows(conn)
        for item in rows:
            item["subject_label"] = subject_label(policy, item["subject"])
            item["subject_kind"] = item["subject"][:1]
        options = self.directory.filter_options()
        options["family"] = policy.family_codes(active_only=False)
        edit = next((r for r in rows if r["id"] == edit_id), None)
        return {"grants": rows, "options": options,
                "groups": sorted((g for g in policy.groups.values() if g["active"]), key=lambda g: g["name"]),
                "edit": edit, "field": field or (edit["field"] if edit else "family")}

    def save_filter(self, action, grant_id, field, screen, subject, values, hidden):
        def work(conn):
            if action == "delete":
                grants_repository.delete_filter(conn, grant_id)
                return
            if field not in FIELDS:
                raise AdminError("Choose a field.")
            if screen and screen not in screen_keys():
                raise AdminError("Choose a screen.")
            if not subject.startswith("g:"):
                raise AdminError("Choose a group.")
            grants_repository.save_filter(conn, field, screen, subject, values, not hidden)
        self.write(work)

    def links_page(self, kind, filters):
        policy = self.policies.current()
        limit = int(for_policy(policy)["lists.link_rows"])
        found = self.directory.link_rows(kind, filters, policy.default_plant(), limit)
        return {"rows": found.get("rows", []), "total": found.get("total", 0), "limit": limit,
                "plants": policy.plant_list(False), "plant_codes": {p["id"]: p["code"] for p in policy.plants.values()},
                "default_plant": policy.default_plant(), "families": policy.family_codes(active_only=False)}

    def assign_links(self, kind, payload):
        policy = self.policies.current()
        if kind not in LINK_KINDS:
            raise AdminError("Choose what to link.")
        if payload.get("plant_id") not in policy.plants:
            raise AdminError("Choose the plant.")
        return self.directory.assign_links(kind, dict(payload, default_plant=policy.default_plant() or 0))

    def settings_page(self, today, placeholder):
        policy = self.policies.current()
        values = {key: policy.setting(key, "") for key, _label, _kind, _help in SETTINGS}
        date_key = dates.valid_key(policy.setting("date_format", dates.DEFAULT))
        formats = [(key, placeholder(key), dates.date_text(today, key)) for key in dates.FORMATS]
        with self.database.reading() as conn:
            plants = plants_repository.times(conn)
        for p in plants:
            p["zone"] = p["timezone"] if clock.valid_zone(p["timezone"]) else clock.DEFAULT_ZONE
            p["now"] = dates.datetime_text(clock.now(p["zone"]), date_key)
        return {"settings": SETTINGS, "values": values, "plants": plants, "zones": clock.zones(),
                "default_zone": clock.DEFAULT_ZONE, "date_formats": formats, "date_format": date_key}

    def save_settings(self, values, date_format, zones, unknown_zone_message):
        def work(conn):
            for key, value in values.items():
                settings_repository.save(conn, key, value)
            if date_format in dates.FORMATS:
                settings_repository.save(conn, "date_format", date_format)
            for plant_id in plants_repository.ids(conn):
                zone = zones.get(plant_id, "")
                if not zone:
                    continue
                if not clock.valid_zone(zone):
                    raise AdminError(unknown_zone_message(zone))
                plants_repository.set_timezone(conn, plant_id, zone)
        self.write(work)
        policy = self.policies.current()
        clock.share_with_database(policy.plant_zone(None, clock.DEFAULT_ZONE))

    def simulate_page(self):
        policy = self.policies.current()
        return {"groups": sorted((g for g in policy.groups.values() if g["active"]), key=lambda g: g["name"])}

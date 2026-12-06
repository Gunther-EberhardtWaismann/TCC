import base64
import json
import re
from dataclasses import dataclass, field

GROUP_CLAIMS = ("groups", "http://schemas.microsoft.com/ws/2008/06/identity/claims/groups")
OBJECT_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)


def is_object_id(value):
    return bool(OBJECT_ID.match(str(value or "").strip()))


@dataclass(frozen=True)
class Claims:
    groups: frozenset = field(default_factory=frozenset)
    overage: bool = False


def decode_principal(value):
    try:
        padded = value + "=" * (-len(value) % 4)
        data = json.loads(base64.b64decode(padded).decode("utf-8"))
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    groups, overage = set(), False
    for claim in data.get("claims") or []:
        typ, val = claim.get("typ", ""), claim.get("val", "")
        if typ in GROUP_CLAIMS and val:
            groups.add(str(val))
        elif typ == "_claim_names" and "groups" in str(val):
            overage = True
    return Claims(frozenset(groups), overage)

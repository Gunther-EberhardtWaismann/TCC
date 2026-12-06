from types import MappingProxyType

FIELDS = MappingProxyType({
    "family": ("Product family", ("family",)),
    "storage_location": ("Storage location", ("storage_location",)),
    "mrp_controller": ("MRP controller", ("mrp_controller", "mrp", "planner")),
    "customer": ("Customer", ("customer",)),
    "process": ("Process", ("process",)),
    "pdcl": ("Product line (PDCL)", ("pdcl",)),
    "loop": ("Loop", ("loop",)),
    "machine": ("Machine", ("machine", "mae")),
    "mrp_element": ("MRP element", ("mrp_element", "element")),
})
FIELD_ORDER = tuple(FIELDS)
ID_PARAMS = frozenset({"machine"})
DEPARTMENT_FILL = frozenset({"mae"})
FILL_EMPTY = MappingProxyType({
    "/sequencing": ("storage_location", "process", "loop"),
    "/timeline": ("storage_location", "customer", "process", "mrp_controller"),
    "/requirements-calendar": ("storage_location", "mrp_controller"),
    "/schedule": ("mrp",),
    "/indicators": ("pdcl", "process", "mae"),
    "/indicators/setup": ("pdcl", "process", "mae"),
    "/indicators/monthly": ("pdcl", "process", "mae"),
    "/indicators/confirmations": ("pdcl", "mae"),
    "/indicators/requirements": ("customer", "planner"),
    "/sap-kanbans": ("family", "loop"),
})
PARAM_FIELD = MappingProxyType({**{p: field for field, (_, params) in FIELDS.items() for p in params},
                                "customer_name": "customer"})

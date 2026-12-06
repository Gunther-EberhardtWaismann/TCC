import pandas as pd

from .sap_tables import LINK_COLUMNS, OPERATION_COLUMNS, ROUTING_COLUMNS

KEYS = ("task_type", "group_no", "group_counter")
OPERATION_FIELDS = ("task_type", "group_no", "node", "op_no", "control_key", "work_center_id", "description",
                    "description2", "unit", "base_qty", "std_value_1", "std_unit_1", "std_value_2", "std_unit_2",
                    "std_value_3", "std_unit_3")
HEADER_FIELDS = ("task_type", "group_no", "group_counter", "description", "status", "usage", "lot_size_from",
                 "lot_size_to", "unit")


def current(frame, key, counter="counter", as_of=None, deleted="deletion_flag"):
    x = frame[frame["valid_from"] <= as_of] if as_of else frame
    x = x.sort_values(["valid_from", counter]).groupby(list(key), sort=False, as_index=False).tail(1)
    if deleted and deleted in x:
        x = x[x[deleted] != "X"]
    return x


def empty_links():
    return pd.DataFrame(columns=list(LINK_COLUMNS))


def mast_links(mast, stock_items, routed_parents):
    if mast is None or mast.empty:
        return empty_links(), 0
    wanted = mast[(mast["material"] != "") & (mast["bom_no"] != "") & ~mast["material"].isin(routed_parents)].copy()
    if wanted.empty:
        return empty_links(), 0
    wanted["_use"] = wanted["usage"].map({"1": 0, "3": 1}).fillna(2)
    wanted["_alt"] = pd.to_numeric(wanted["alt"], errors="coerce").fillna(0)
    wanted = (wanted.sort_values(["material", "plant", "_use", "_alt", "bom_no"], kind="stable")
              .drop_duplicates(["material", "plant"]))
    wanted["_key"] = wanted["bom_no"].str.lstrip("0")
    items = stock_items[stock_items["bom_type"].isin(["M", ""])].copy()
    items["_key"] = items["bom_no"].str.lstrip("0")
    items = items[["_key", "item_node", "component", "quantity", "unit", "item_no"]]
    joined = wanted[["material", "plant", "bom_no", "_key"]].merge(items, on="_key")
    joined = joined[joined["component"] != joined["material"]]
    joined = joined.drop_duplicates(["material", "plant", "_key", "item_node"])
    without_items = int(wanted["material"].nunique() - joined["material"].nunique())
    if joined.empty:
        return empty_links(), without_items
    joined["group_no"] = joined["group_counter"] = joined["operation_no"] = ""
    joined["work_center_id"] = joined["work_center"] = ""
    joined["source"] = "mast"
    links = joined.rename(columns={"material": "parent_material"})[list(LINK_COLUMNS)]
    return links.sort_values(["parent_material", "item_no", "component"], kind="stable"), without_items


def material_operations(routings, nodes, ops, centers):
    keys = list(KEYS)
    mat_ops = (routings[["material", "plant"] + keys]
               .merge(nodes[keys + ["sequence", "node"]], on=keys)
               .merge(ops[list(OPERATION_FIELDS)], on=["task_type", "group_no", "node"])
               .merge(centers, on="work_center_id", how="left"))
    mat_ops["work_center"] = mat_ops["work_center"].fillna("")
    mat_ops["_seq"] = pd.to_numeric(mat_ops["sequence"], errors="coerce").fillna(0)
    return mat_ops.sort_values(["material", "group_no", "group_counter", "op_no", "_seq"])


def routing_links(routings, nodes, comps, stock_items, ops, centers):
    keys = list(KEYS)
    links = (routings[["material", "plant"] + keys]
             .merge(nodes[keys + ["node"]], on=keys)
             .merge(comps[["task_type", "group_no", "node", "group_counter", "bom_type", "bom_no", "bom_item_node"]],
                    on=["task_type", "group_no", "group_counter", "node"])
             .merge(stock_items[["bom_type", "bom_no", "item_node", "component", "quantity", "unit", "item_no"]],
                    left_on=["bom_type", "bom_no", "bom_item_node"], right_on=["bom_type", "bom_no", "item_node"])
             .merge(ops[["task_type", "group_no", "node", "op_no", "work_center_id"]],
                    on=["task_type", "group_no", "node"], how="left")
             .merge(centers, on="work_center_id", how="left"))
    links["work_center"] = links["work_center"].fillna("")
    links["work_center_id"] = links["work_center_id"].fillna("")
    links["op_no"] = links["op_no"].fillna("")
    links = links[links["component"] != links["material"]]
    links = links.drop_duplicates(["material", "group_no", "group_counter", "bom_no", "bom_item_node"])
    links["source"] = "routing"
    return links.rename(columns={"material": "parent_material", "op_no": "operation_no"})[list(LINK_COLUMNS)]


def build(frames, as_of):
    mapl = frames["material_task_lists"]
    mapl = mapl[mapl["task_type"] == "N"]
    headers = current(frames["task_list_headers"], KEYS, as_of=as_of)
    mapl = current(mapl, ("material",) + KEYS, as_of=as_of)
    routings = mapl.merge(headers[list(HEADER_FIELDS)], on=list(KEYS), how="inner")
    nodes = current(frames["task_list_nodes"], KEYS + ("node",), as_of=as_of)
    ops = current(frames["operations"], ("task_type", "group_no", "node"), as_of=as_of)
    comps = current(frames["operation_components"],
                    ("task_type", "group_no", "node", "bom_type", "bom_no", "bom_alt", "bom_item_node"), as_of=as_of)
    items = current(frames["bom_items"], ("bom_type", "bom_no", "item_node"), as_of=as_of, deleted=None)
    centers = frames["work_centers"][["id", "code"]].drop_duplicates("id").rename(
        columns={"id": "work_center_id", "code": "work_center"})
    mat_ops = material_operations(routings, nodes, ops, centers)
    stock_items = items[(items["item_category"] == "L") & (items["component"] != "")]
    link_rows = routing_links(routings, nodes, comps, stock_items, ops, centers)
    extra_links, mast_without_items = mast_links(frames["sap_mast"], stock_items, set(link_rows["parent_material"]))
    if len(extra_links):
        link_rows = pd.concat([link_rows, extra_links], ignore_index=True)
    counters = {"links": len(link_rows), "operations": len(mat_ops), "materials": int(routings["material"].nunique()),
                "mast_links": len(extra_links), "mast_materials": int(extra_links["parent_material"].nunique()),
                "mast_without_items": mast_without_items}
    tables = (("bom_links", link_rows), ("material_operations", mat_ops[list(OPERATION_COLUMNS)]),
              ("material_routings", routings[list(ROUTING_COLUMNS)]))
    return tables, counters


def rebuilt_message(build_info):
    build_info = build_info or {}
    if build_info.get("mast_without_items"):
        return "BoM rebuilt. Some materials of the MAST have no items in the STPO: load the complete STPO."
    if build_info.get("mast_materials"):
        return "BoM rebuilt, including the materials without routing that the MAST links."
    return "BoM rebuilt."

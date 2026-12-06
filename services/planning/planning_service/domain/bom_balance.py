def counted_of(result):
    return {c["material"]: c for c in result.get("stock_chain") or []}


def item_of(item, stock, counted):
    found = counted.get(item["material"])
    return dict(item, stock=stock.get(item["material"], 0.0), counted=found is not None,
                pieces=found["pieces"] if found else 0)


def extra_items(counted, shown):
    return [{"material": code, "description": c.get("description", ""), "level": max(0, int(c["level"]) - 2),
             "quantity": None, "unit": "", "stock": c["stock"], "counted": True, "pieces": c["pieces"]}
            for code, c in counted.items() if code not in shown]


def annotate(results, tree, stock):
    out = {}
    for r in results:
        code = r.get("material")
        if not code or code in out:
            continue
        counted = counted_of(r)
        down = tree.get(code) or {"items": [], "more": 0}
        items = [item_of(i, stock, counted) for i in down["items"]]
        items += extra_items(counted, {i["material"] for i in items})
        if items:
            out[code] = {"items": items, "more": down["more"]}
    return out


def codes_of(tree):
    return {i["material"] for down in tree.values() for i in down["items"]}

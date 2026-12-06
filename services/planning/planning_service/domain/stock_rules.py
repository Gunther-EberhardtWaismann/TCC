BLOCKED_CATEGORIES = ("Q", "S", "R")
FREE = "COALESCE(TRIM(stock_category), '') = ''"


def free_sql(alias=""):
    return FREE.replace("stock_category", f"{alias}.stock_category") if alias else FREE


def blocked_sql(alias=""):
    return f"NOT ({free_sql(alias)})"


def is_free(category):
    return not str(category or "").strip()

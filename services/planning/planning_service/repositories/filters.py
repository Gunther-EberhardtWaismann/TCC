def filters_sql(filters, valid_columns):
    clauses, params = "", []
    for column, value in (filters or {}).items():
        if column == "__scope__":
            clauses += value[0]
            params += list(value[1])
        elif value and column in valid_columns:
            clauses += f" AND {column} LIKE ?"
            params.append(f"%{value}%")
    return clauses, params

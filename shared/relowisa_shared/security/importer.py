def importer(user):
    if user.admin or user.families:
        return user
    if user.all_departments:
        return user.with_changes(admin=True)
    if user.departments:
        return user.with_changes(managed_departments=frozenset(user.departments))
    return user

from .principal import Principal


def build_principal(policy, groups=(), authenticated=True, reason="", overage=False, entra_groups=None):
    powers = policy.group_powers(frozenset(groups))
    return Principal(groups=frozenset(groups), entra_groups=frozenset(groups if entra_groups is None else entra_groups),
                     authenticated=authenticated, reason=reason, overage=overage, **powers)


def with_directory_groups(policy, entra_groups, authenticated=True, overage=False):
    return build_principal(policy, set(entra_groups), authenticated, "", overage, entra_groups=entra_groups)
